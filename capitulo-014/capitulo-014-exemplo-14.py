# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-014/capitulo-014-exemplo-14.py
"""Offline tests for Chapter 13: validation, tools and the approval gate."""
import contextlib
import dataclasses
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import agent
import tools

LOG_TEXT = (
    "09:00 INFO started\n"
    "09:01 ERROR failed to save item 57\n"
    "09:02 INFO item 57 saved\n"
    "09:05 ERROR timeout\n"
)


class Tty(io.StringIO):
    """A fake stdin that claims to be an interactive terminal."""

    def isatty(self):
        return True


def tool_call(name, args, call_id="call_1"):
    """Build a fake tool call shaped like the API response."""
    return {"id": call_id, "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)}}


def reply(content="", calls=None):
    """Build a fake assistant message."""
    return {"role": "assistant", "content": content, "tool_calls": calls or []}


class ValidationTests(unittest.TestCase):
    SEARCH = tools.TOOLS["search_text"].parameters
    NOTE = tools.TOOLS["create_note"].parameters

    def problems(self, schema, args):
        """Return the validation error text for args ('' if they are valid)."""
        try:
            tools.validate_args(schema, args)
        except ValueError as exc:
            return str(exc)
        return ""

    def test_defaults_are_applied(self):
        clean = tools.validate_args(self.SEARCH, {"query": "x"})
        self.assertEqual(clean, {"query": "x", "max_results": 20})

    def test_missing_required_parameter(self):
        text = self.problems(self.SEARCH, {})
        self.assertIn("missing required parameter 'query'", text)

    def test_unknown_parameter_is_rejected(self):
        text = self.problems(self.SEARCH, {"query": "x", "cmd": "ls"})
        self.assertIn("unknown parameter 'cmd'", text)

    def test_wrong_type_is_rejected(self):
        text = self.problems(self.SEARCH, {"query": "x", "max_results": "5"})
        self.assertIn("must be of type integer", text)

    def test_bool_is_not_an_integer(self):
        text = self.problems(self.SEARCH, {"query": "x", "max_results": True})
        self.assertIn("must be of type integer", text)

    def test_numeric_range(self):
        low = self.problems(self.SEARCH, {"query": "x", "max_results": 0})
        high = self.problems(self.SEARCH, {"query": "x", "max_results": 51})
        edge = self.problems(self.SEARCH, {"query": "x", "max_results": 50})
        self.assertIn("must be at least 1", low)
        self.assertIn("must be at most 50", high)
        self.assertEqual(edge, "")

    def test_enum(self):
        text = self.problems(self.NOTE, {"name": "a", "text": "b", "extension": "exe"})
        self.assertIn("must be one of: md, txt", text)

    def test_pattern(self):
        for bad in ("../x", "Nota", ""):
            text = self.problems(self.NOTE, {"name": bad, "text": "b"})
            self.assertIn("invalid format", text)
        self.assertEqual(self.problems(self.NOTE, {"name": "nota-1", "text": "b"}), "")

    def test_arguments_must_be_an_object(self):
        self.assertIn("JSON object", self.problems(self.SEARCH, ["a"]))

    def test_all_problems_are_reported_together(self):
        text = self.problems(self.SEARCH, {"query": 5, "foo": 1})
        self.assertIn("unknown parameter 'foo'", text)
        self.assertIn("'query' must be of type string", text)


class RegistryTests(unittest.TestCase):
    def test_write_tools_have_a_preview(self):
        for tool in tools.TOOLS.values():
            if tool.writes:
                self.assertIsNotNone(tool.preview, tool.name)

    def test_schemas_are_closed_objects(self):
        for tool in tools.TOOLS.values():
            schema = tool.parameters
            self.assertEqual(schema["type"], "object", tool.name)
            self.assertIs(schema["additionalProperties"], False, tool.name)
            self.assertLessEqual(set(schema["required"]), set(schema["properties"]))


class WorkspaceCase(unittest.TestCase):
    """Base class: a temporary workspace and log file for every test."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.ws = self.root / "workspace"
        self.ws.mkdir()
        (self.ws / "about.txt").write_text("Project Aurora\n", encoding="utf-8")
        (self.ws / "app.log").write_text(LOG_TEXT, encoding="utf-8")
        (self.ws / ".env").write_text("ERROR=fake\n", encoding="utf-8")
        log = self.root / "logs" / "log.jsonl"
        for target, name, value in ((tools, "WORKSPACE", self.ws),
                                    (agent, "LOG_FILE", log)):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)


class ToolTests(WorkspaceCase):
    def test_search_text_finds_lines_and_total(self):
        result = tools.search_text("error")  # the .env line must not count
        self.assertEqual(result, "app.log:2: 09:01 ERROR failed to save item 57\n"
                                 "app.log:4: 09:05 ERROR timeout\n"
                                 "total matches: 2")

    def test_search_text_limits_the_listed_hits(self):
        lines = tools.search_text("item", max_results=1).splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[-1], "total matches: 2")

    def test_create_note_writes_a_new_file(self):
        result = tools.create_note("nota", "hello")
        self.assertTrue(result.startswith("OK: created notes/nota.md"))
        saved = (self.ws / "notes" / "nota.md").read_text(encoding="utf-8")
        self.assertEqual(saved, "hello")

    def test_create_note_never_overwrites(self):
        tools.create_note("nota", "first")
        with self.assertRaises(ValueError):
            tools.create_note("nota", "second")
        saved = (self.ws / "notes" / "nota.md").read_text(encoding="utf-8")
        self.assertEqual(saved, "first")

    def test_create_note_rejects_bad_names(self):
        for bad in ("../evil", "con", "A", "com1", "x" * 41):
            with self.assertRaises(ValueError, msg=bad):
                tools.create_note(bad, "text")

    def test_create_note_blocks_a_symlinked_folder(self):
        outside = self.root / "outside"
        outside.mkdir()
        try:
            (self.ws / "notes").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are not available here")
        with self.assertRaises(ValueError):
            tools.create_note("nota", "text")
        self.assertEqual(list(outside.iterdir()), [])


class LoopTests(WorkspaceCase):
    def run_loop(self, replies, approve=False):
        """Run the loop with scripted replies and a fake human answer."""
        with (mock.patch.object(agent, "call_model", side_effect=replies) as model,
              mock.patch.object(agent, "ask_human", return_value=approve) as ask,
              contextlib.redirect_stdout(io.StringIO())):
            code = agent.run_agent("question")
        return code, model, ask

    def tool_messages(self, model):
        """Return the tool messages the loop sent back to the fake model."""
        history = model.call_args_list[-1].args[0]
        return [m for m in history if m["role"] == "tool"]

    def test_denied_write_changes_nothing(self):
        note = tool_call("create_note", {"name": "nota", "text": "hello"})
        code, model, ask = self.run_loop([reply(calls=[note]), reply("ok")])
        self.assertEqual(code, 0)
        ask.assert_called_once()
        self.assertFalse((self.ws / "notes" / "nota.md").exists())
        self.assertTrue(self.tool_messages(model)[0]["content"].startswith("DENIED"))

    def test_approved_write_creates_the_file(self):
        note = tool_call("create_note", {"name": "nota", "text": "hello"})
        _, model, ask = self.run_loop([reply(calls=[note]), reply("ok")], approve=True)
        self.assertTrue((self.ws / "notes" / "nota.md").exists())
        self.assertTrue(
            self.tool_messages(model)[0]["content"].startswith("OK: created"))
        shown = ask.call_args.args[0]  # the human must see the real path and text
        self.assertIn("notes/nota.md", shown)
        self.assertIn("hello", shown)

    def test_dry_run_writes_nothing(self):
        note = tool_call("create_note", {"name": "nota", "text": "hello"})
        with mock.patch.object(agent, "DRY_RUN", True):
            _, model, ask = self.run_loop([reply(calls=[note]), reply("ok")],
                                          approve=True)
        ask.assert_not_called()
        self.assertFalse((self.ws / "notes" / "nota.md").exists())
        self.assertTrue(self.tool_messages(model)[0]["content"].startswith("DRY-RUN"))

    def test_invalid_arguments_come_back_as_text(self):
        bad = tool_call("search_text", {"query": "x", "max_results": 999})
        code, model, _ = self.run_loop([reply(calls=[bad]), reply("ok")])
        self.assertEqual(code, 0)
        self.assertTrue(self.tool_messages(model)[0]["content"]
                        .startswith("ERROR: invalid arguments"))

    def test_write_limit(self):
        calls = [tool_call("create_note", {"name": "a", "text": "one"}, "c1"),
                 tool_call("create_note", {"name": "b", "text": "two"}, "c2")]
        with mock.patch.object(agent, "MAX_WRITES", 1):
            _, model, ask = self.run_loop([reply(calls=calls), reply("ok")],
                                          approve=True)
        messages = self.tool_messages(model)
        self.assertTrue(messages[0]["content"].startswith("OK: created"))
        self.assertTrue(messages[1]["content"].startswith("ERROR: write limit"))
        self.assertEqual(ask.call_count, 1)
        self.assertTrue((self.ws / "notes" / "a.md").exists())
        self.assertFalse((self.ws / "notes" / "b.md").exists())

    def test_parallel_calls_get_one_result_each(self):
        calls = [tool_call("list_files", {"path": "."}, "c1"),
                 tool_call("read_file", {"path": "about.txt"}, "c2")]
        _, model, _ = self.run_loop([reply(calls=calls), reply("done")])
        ids = [m["tool_call_id"] for m in self.tool_messages(model)]
        self.assertEqual(ids, ["c1", "c2"])

    def test_log_has_status_and_hides_note_text(self):
        note = tool_call("create_note", {"name": "nota", "text": "MARCADOR-UNICO"})
        self.run_loop([reply(calls=[note]), reply("ok")], approve=True)
        log = agent.LOG_FILE.read_text(encoding="utf-8")
        self.assertIn('"status": "ok"', log)
        self.assertIn("<14 chars>", log)
        self.assertNotIn("MARCADOR-UNICO", log)

    def test_unexpected_exception_does_not_leak_details(self):
        def boom(path):
            raise PermissionError("/very/secret/path")

        broken = dataclasses.replace(tools.TOOLS["read_file"], func=boom)
        with mock.patch.dict(tools.TOOLS, {"read_file": broken}):
            text, status, _ = agent.execute("read_file", {"path": "about.txt"}, 3)
        self.assertEqual(status, "error")
        self.assertNotIn("secret", text)


class HumanTests(unittest.TestCase):
    def ask(self, stdin):
        """Call ask_human with a fake stdin, hiding the prompt on stderr."""
        with mock.patch("sys.stdin", stdin), \
                contextlib.redirect_stderr(io.StringIO()):
            return agent.ask_human("preview")

    def test_ask_human_denies_without_terminal(self):
        self.assertFalse(self.ask(io.StringIO("s\n")))

    def test_ask_human_accepts_s(self):
        self.assertTrue(self.ask(Tty("s\n")))

    def test_ask_human_default_is_no(self):
        self.assertFalse(self.ask(Tty("\n")))

    def test_printable_neutralizes_control_characters(self):
        self.assertEqual(agent.printable("a\x1b[2Jb"), "a\\u001b[2Jb")
        self.assertEqual(agent.printable("não\nok"), "não\nok")


if __name__ == "__main__":
    unittest.main()