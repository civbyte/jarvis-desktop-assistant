import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from main import Assistant, execute
from memory import Store


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = Store(Path(self.temp.name))
        self.desktop = Mock()
        self.assistant = Assistant(self.store, self.desktop)

    def test_open_chrome(self):
        self.assistant.respond("Jarvis, open Chrome")
        self.desktop.open.assert_called_once_with("chrome")

    def test_notes_preserve_case_and_command_words(self):
        self.assistant.respond("take note Update time and stop errors")
        self.assertEqual(self.store.entries("notes"), "Update time and stop errors")

    def test_reminder_with_time(self):
        self.assistant.respond("remind me time to call")
        self.assertEqual(self.store.entries("reminders"), "time to call")

    def test_memory_persists(self):
        self.assistant.respond("my name is Alex Morgan")
        self.assertEqual(Store(Path(self.temp.name)).load()["name"], "Alex Morgan")
        self.assertIn("Alex Morgan", self.assistant.respond("what is my name")[0])

    def test_generic_memory(self):
        self.assistant.respond("remember project CivByte")
        self.assertEqual(self.assistant.respond("what is project")[0], "project: CivByte")

    def test_unknown_does_not_exit(self):
        self.assertFalse(self.assistant.respond("stopwatch")[1])

    def test_exit(self):
        self.assertTrue(self.assistant.respond("Jarvis goodbye")[1])

    def test_empty_note_is_not_created(self):
        self.assistant.respond("take note")
        self.assertEqual(self.store.entries("notes"), "")

    def test_invalid_memory_is_not_destroyed(self):
        self.store.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            self.store.remember("name", "Alex")
        self.assertEqual(self.store.path.read_text(), "{broken")

    def test_missing_dependency_is_handled(self):
        self.desktop.status.side_effect = ImportError("psutil")
        message, done = execute(self.assistant, "battery")
        self.assertIn("Could not complete", message)
        self.assertFalse(done)


if __name__ == "__main__":
    unittest.main()
