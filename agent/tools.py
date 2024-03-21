class ToolError(RuntimeError):
    pass


class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, name, description, schema, handler):
        if name in self._tools:
            raise ToolError(f"duplicate tool: {name}")
        self._tools[name] = {"name": name, "description": description, "schema": schema, "handler": handler}

    def describe(self):
        return [{key: tool[key] for key in ("name", "description", "schema")} for tool in self._tools.values()]

    def call(self, name, **kwargs):
        if name not in self._tools:
            raise ToolError(f"unknown tool: {name}")
        try:
            return self._tools[name]["handler"](**kwargs)
        except TypeError as exc:
            raise ToolError(f"bad arguments for tool {name}: {exc}") from exc


def build_registry():
    from .prune import prune_snapshots
    from .snapshot import create_snapshot
    from .verify import verify_snapshot

    registry = ToolRegistry()
    registry.register("snapshot", "Copy configured sources into a checksummed snapshot.", {"manifest": "object", "snapshot_id": "string?"}, create_snapshot)
    registry.register("verify", "Re-hash a snapshot and report missing, changed, or extra files.", {"store": "string", "snapshot_id": "string"}, verify_snapshot)
    registry.register("prune", "Move snapshots beyond retention into reversible trash.", {"store": "string", "keep": "integer"}, prune_snapshots)
    return registry
