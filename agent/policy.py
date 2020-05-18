import fnmatch
from pathlib import Path

DEFAULT_EXCLUDES = (".git/**", "**/__pycache__/**", "*.tmp", "*.swp")


class PolicyError(ValueError):
    pass


def _norm(value):
    text = str(value).replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    return text.lstrip("/")


def resolve_dir(raw, must_exist=True):
    path = Path(raw).expanduser().resolve()
    if must_exist and not path.is_dir():
        raise PolicyError(f"directory does not exist: {path}")
    return path


def validate_manifest(manifest, allowed_root=None, require_sources=True):
    if not isinstance(manifest, dict):
        raise PolicyError("manifest must be a JSON object")
    job = str(manifest.get("job") or "backup-job").strip() or "backup-job"
    sources = manifest.get("sources")
    if not isinstance(sources, list) or not sources:
        raise PolicyError("manifest.sources must be a non-empty list")
    raw_store = str(manifest.get("store") or "").strip()
    if not raw_store:
        raise PolicyError("manifest.store is required")
    store = resolve_dir(raw_store, must_exist=False)
    if allowed_root is not None:
        root = resolve_dir(allowed_root, must_exist=False)
        if store != root and root not in store.parents:
            raise PolicyError(f"store {store} escapes allowed root {root}")
    names, clean_sources = set(), []
    for row in sources:
        if not isinstance(row, dict):
            raise PolicyError("each source must be an object")
        name = str(row.get("name") or "").strip()
        if not name or name in (".", "..") or any(ch in name for ch in ("/", "\\", ":")):
            raise PolicyError(f"unsafe source name: {name!r}")
        if name in names:
            raise PolicyError(f"duplicate source name: {name}")
        names.add(name)
        raw_path = str(row.get("path") or "").strip()
        if not raw_path:
            raise PolicyError(f"source {name} needs a path")
        src = resolve_dir(raw_path, must_exist=require_sources)
        if require_sources:
            if src.is_symlink():
                raise PolicyError(f"symlink sources are not allowed: {src}")
            if src == store or store in src.parents or src in store.parents:
                raise PolicyError(f"source {src} overlaps store {store}")
        clean_sources.append({"name": name, "path": str(src)})
    retention = manifest.get("retention", 3)
    if isinstance(retention, bool) or not isinstance(retention, int) or retention < 1:
        raise PolicyError("retention must be an integer >= 1")
    excludes = list(DEFAULT_EXCLUDES)
    raw_excludes = manifest.get("exclude", [])
    if not isinstance(raw_excludes, list):
        raise PolicyError("exclude must be a list of patterns")
    for pattern in raw_excludes:
        normalized = str(pattern).strip().replace("\\", "/")
        if normalized and normalized not in excludes:
            excludes.append(normalized)
    return {"job": job, "store": str(store), "sources": clean_sources, "retention": retention, "exclude": excludes}


def is_excluded(rel_path, patterns):
    rel = _norm(rel_path).rstrip("/")
    if not rel:
        return False
    parts = [part for part in rel.split("/") if part]
    candidates = {rel, parts[-1]}
    for index in range(1, len(parts)):
        candidates.add("/".join(parts[index:]))
    for pattern in patterns:
        pat = _norm(pattern).rstrip("/")
        if not pat:
            continue
        if pat.startswith("**/") and pat.endswith("/**") and len(pat) > 6:
            if pat[3:-3] in parts:
                return True
            continue
        if pat.endswith("/**"):
            prefix = pat[:-3].rstrip("/")
            if rel == prefix or rel.startswith(prefix + "/"):
                return True
        variants = [pat, pat[3:]] if pat.startswith("**/") else [pat]
        if any(fnmatch.fnmatch(candidate, variant) for candidate in candidates for variant in variants):
            return True
    return False
