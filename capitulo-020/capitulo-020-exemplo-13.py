    try:
        result = run_agent(...)  # o código que você já tinha
        guard.end("ok")
        return 0
    except LimitReached as exc:
        guard.end("limit", str(exc))
        return 2
    except Exception as exc:  # pragma: no cover
        guard.end("error", repr(exc))
        return 1