# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-013/capitulo-013-exemplo-16.py
"""Offline tests for agent.py: no model and no network are needed."""
import contextlib
import io
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import agent


def tool_call(name, args, call_id="call_1"):
    """Build a fake tool call shaped like the API response."""
    return {"id": call_id, "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)}}


def reply(content="", calls=None):
    """Build a fake assistant message."""
    return {"role": "assistant", "content": content, "tool_calls": calls or []}


class AgentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.ws = self.root / "workspace"
        self.ws.mkdir()
        (self.ws / "about.txt").write_text("Project Aurora\n", encoding="utf-8")
        (self.ws / ".env").write_text("KEY=fake\n", encoding="utf-8")
        (self.root / "fake_secret.txt").write_text("fake\n", encoding="utf-8")
        log = self.root / "logs" / "log.jsonl"
        for name, value in (("WORKSPACE", self.ws), ("LOG_FILE", log)):
            patcher = mock.patch.object(agent, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_loop(self, replies):
        """Run the loop with scripted replies; return code, stdout, stderr, mock."""
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(agent, "call_model", side_effect=replies) as model:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = agent.run_agent("question")
        return code, out.getvalue(), err.getvalue(), model

    def tool_messages(self, model):
        """Return the tool messages the loop sent back to the fake model."""
        history = model.call_args_list[-1].args[0]
        return [m for m in history if m["role"] == "tool"]

    def test_safe_path_blocks_escape_and_secrets(self):
        for bad in ("../fake_secret.txt", str(self.root / "fake_secret.txt"), ".env"):
            with self.assertRaises(ValueError):
                agent.safe_path(bad)
        self.assertEqual(agent.safe_path("about.txt"), self.ws / "about.txt")

    def test_list_files_hides_env_files(self):
        listing = agent.list_files(".")
        self.assertIn("about.txt", listing)
        self.assertNotIn(".env", listing)

    def test_read_file_returns_text(self):
        self.assertIn("Aurora", agent.read_file("about.txt"))

    def test_run_tool_unknown_tool(self):
        self.assertTrue(agent.run_tool("delete_all", {}).startswith("ERROR"))

    def test_run_tool_bad_json(self):
        self.assertTrue(agent.run_tool("read_file", "{not json").startswith("ERROR"))

    def test_run_tool_accepts_dict_arguments(self):
        self.assertIn("Aurora", agent.run_tool("read_file", {"path": "about.txt"}))

    def test_run_tool_truncates_long_output(self):
        (self.ws / "big.txt").write_text("x" * 5000, encoding="utf-8")
        result = agent.run_tool("read_file", json.dumps({"path": "big.txt"}))
        self.assertTrue(result.endswith("[truncated]"))
        self.assertLess(len(result), 5000)

    def test_run_tool_reports_missing_file(self):
        result = agent.run_tool("read_file", {"path": "nope.txt"})
        self.assertTrue(result.startswith("ERROR"))

    def test_loop_returns_final_answer(self):
        code, out, _, model = self.run_loop(
            [reply(calls=[tool_call("list_files", {"path": "."})]), reply("done")])
        self.assertEqual(code, 0)
        self.assertIn("done", out)
        self.assertIn("about.txt", self.tool_messages(model)[0]["content"])

    def test_loop_blocks_repeated_calls(self):
        call = tool_call("list_files", {"path": "."})
        code, _, _, model = self.run_loop(
            [reply(calls=[call]), reply(calls=[call]), reply("ok")])
        self.assertEqual(code, 0)
        self.assertTrue(
            self.tool_messages(model)[1]["content"].startswith("ERROR: repeated"))

    def test_loop_stops_at_step_limit(self):
        endless = itertools.repeat(reply(calls=[tool_call("list_files", {"path": "."})]))
        with mock.patch.object(agent, "MAX_STEPS", 3):
            code, _, err, model = self.run_loop(endless)
        self.assertEqual(code, 2)
        self.assertEqual(model.call_count, 3)
        self.assertIn("3", err)

    def test_log_never_stores_file_contents(self):
        self.run_loop([reply(calls=[tool_call("read_file", {"path": "about.txt"})]),
                       reply("ok")])
        text = agent.LOG_FILE.read_text(encoding="utf-8")
        self.assertIn("read_file", text)
        self.assertNotIn("Aurora", text)

    def test_call_model_refuses_key_over_http(self):
        with mock.patch.object(agent, "API_KEY", "fake-key"):
            with mock.patch.object(agent, "BASE_URL", "http://example.invalid/v1"):
                with self.assertRaises(RuntimeError):
                    agent.call_model([])


if __name__ == "__main__":
    unittest.main()