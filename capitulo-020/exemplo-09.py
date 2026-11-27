    def _policy_for(self, tool_name: str) -> str:
        """Return 'allow', 'deny', 'dry_run' or 'ask' for a given tool."""
        table = (self.policy or {}).get("ferramentas") or (self.policy or {}).get("tools") or {}
        default = (self.policy or {}).get("padrao") or (self.policy or {}).get("default") or "ask"
        value = str(table.get(tool_name, default)).lower()
        if value not in ("allow", "deny", "dry_run", "ask"):
            return "deny"
        return value