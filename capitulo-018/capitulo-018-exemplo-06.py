        self.calls += 1
        handler, is_write = self._tools[name]
        # Reject unexpected or missing arguments before anything runs.
        try:
            inspect.signature(handler).bind(**args)
        except TypeError:
            self._log(name, args, "invalid", "bad arguments")
            return "ERROR: invalid arguments"
        if is_write and self.writes >= self.limits.max_writes: