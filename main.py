"""Jarvis: a command-based desktop assistant with voice and text interfaces."""
import argparse
from datetime import datetime
import logging
import os
from pathlib import Path
import re
import shutil
import subprocess
import webbrowser

from memory import Store

LOG = logging.getLogger(__name__)

APPS = {
    "chrome": "chrome.exe",
    "vscode": "code.cmd",
    "spotify": "spotify.exe",
    "cmd": "cmd.exe",
    "terminal": "cmd.exe",
    "calculator": "calc.exe",
    "notepad": "notepad.exe",
    "paint": "mspaint.exe",
    "control panel": "control.exe",
    "task manager": "taskmgr.exe",
}
WEBSITES = {
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "github": "https://github.com",
    "youtube": "https://youtube.com",
}
FOLDERS = {
    name.lower(): name for name in ("Desktop", "Downloads", "Documents", "Pictures")
}


class Desktop:
    """Boundary for system actions. Only known applications and URLs are opened."""

    def open(self, target: str) -> str:
        if target in WEBSITES:
            if not webbrowser.open(WEBSITES[target]):
                return f"Could not open {target}."
            return f"Opening {target}."
        if target not in APPS and target not in FOLDERS:
            return "Unknown application or website. Type help for available actions."
        if os.name != "nt":
            return "Application and folder launching is supported on Windows."
        if target in FOLDERS:
            folder = Path.home() / FOLDERS[target]
            if not folder.is_dir():
                return f"Folder not found: {target}."
            os.startfile(folder)
            return f"Opening {target}."
        executable = shutil.which(APPS[target])
        if executable is None:
            return f"{target} is not installed or is not on PATH."
        subprocess.Popen([executable], shell=False)
        return f"Opening {target}."

    def screenshot(self, directory: Path) -> str:
        import pyautogui

        filename = directory / f"screenshot-{datetime.now():%Y%m%d-%H%M%S}.png"
        pyautogui.screenshot().save(filename)
        return f"Screenshot saved locally: {filename.name}."

    def status(self, kind: str) -> str:
        import psutil
        if kind == "battery":
            battery = psutil.sensors_battery()
            return f"Battery: {battery.percent}%." if battery else "Battery information is unavailable."
        if kind == "cpu usage":
            return f"CPU usage: {psutil.cpu_percent(interval=0.5)}%."
        return f"RAM usage: {psutil.virtual_memory().percent}%."


HELP = (
    "Commands: open <app, website or folder>; time; date; my name is <name>; "
    "remember <key> <value>; what is <key>; show memory; take note <text>; "
    "show notes; remind me <text>; show reminders; screenshot; battery; "
    "cpu usage; ram usage; exit. Reminders are saved as a list, not scheduled."
)


class Assistant:
    """Parse explicit commands independently of the microphone and desktop."""

    def __init__(self, store: Store, desktop=None):
        self.store = store
        self.desktop = desktop if desktop is not None else Desktop()

    def respond(self, command: str) -> tuple[str, bool]:
        raw = command.strip()
        raw = re.sub(r"^jarvis\b[\s,:-]*", "", raw, count=1, flags=re.I)
        lowered = raw.casefold()
        if not raw or lowered == "help":
            return HELP, False
        if lowered in {"exit", "stop", "goodbye", "quit"}:
            return "Goodbye.", True
        # Prefix commands take precedence over words inside their payload.
        for prefix, kind in (("take note", "notes"), ("remind me", "reminders")):
            if lowered == prefix or lowered.startswith(prefix + " "):
                value = raw[len(prefix):].strip()
                if not value:
                    return "Please provide text.", False
                self.store.append(kind, value)
                return ("Reminder saved to your list." if kind == "reminders"
                        else "Note saved."), False
        if lowered.startswith("open "):
            return self.desktop.open(lowered[5:].strip()), False
        if lowered in APPS:
            return self.desktop.open(lowered), False
        if lowered in {"time", "what time is it", "what is the time"}:
            return datetime.now().strftime("The time is %I:%M %p."), False
        if lowered in {"date", "what is the date", "what is today's date"}:
            return datetime.now().strftime("Today is %d %B %Y."), False
        if lowered in {"show notes", "show reminders"}:
            kind = lowered.removeprefix("show ")
            return self.store.entries(kind) or f"No {kind} saved.", False
        if lowered in {"show memory", "what do you know about me"}:
            data = self.store.load()
            return "\n".join(f"{k}: {v}" for k, v in data.items()) or "Memory is empty.", False
        if lowered == "screenshot":
            return self.desktop.screenshot(self.store.directory), False
        if lowered in {"battery", "cpu usage", "ram usage"}:
            return self.desktop.status(lowered), False
        for phrase, key in (
            ("my name is", "name"),
            ("my favourite season is", "favorite_season"),
            ("my favorite season is", "favorite_season"),
            ("my favourite food is", "favorite_food"),
            ("my favorite food is", "favorite_food"),
        ):
            if lowered.startswith(phrase + " "):
                value = raw[len(phrase):].strip()
                self.store.remember(key, value)
                return f"Remembered {key.replace('_', ' ')}.", False
        if lowered.startswith("remember "):
            parts = raw[9:].strip().split(maxsplit=1)
            if len(parts) != 2:
                return "Use remember <key> <value>.", False
            self.store.remember(parts[0].casefold(), parts[1])
            return f"Remembered {parts[0]}.", False
        if lowered.startswith("what is "):
            key = lowered[8:].strip().removeprefix("my ").replace("favourite", "favorite").replace(" ", "_")
            value = self.store.load().get(key)
            return (f"{key.replace('_', ' ')}: {value}" if value is not None
                    else f"I don't know {key.replace('_', ' ')} yet."), False
        return "Command not recognized. Type help for examples.", False


def execute(assistant, command):
    try:
        return assistant.respond(command)
    except (OSError, ValueError, ImportError) as error:
        LOG.warning("Command could not complete: %s", error)
        return "Could not complete that action. Check the terminal for details.", False


def run_text(assistant):
    print("Jarvis text mode. Type help or exit.")
    while True:
        try:
            command = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        message, done = execute(assistant, command)
        print(message)
        if done:
            return


def run_voice(assistant):
    import speech_recognition as sr
    import pyttsx3

    recognizer = sr.Recognizer()
    engine = pyttsx3.init()

    def speak(message):
        print(message)
        engine.say(message)
        engine.runAndWait()

    print("Voice mode uses Google's online speech recognition. Say Jarvis, then a command.")
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        while True:
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                command = recognizer.recognize_google(audio)
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                continue
            except sr.RequestError as error:
                LOG.warning("Speech service unavailable: %s", error)
                return
            if not re.match(r"^jarvis\b", command, re.I):
                continue
            message, done = execute(assistant, command)
            speak(message)
            if done:
                return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", action="store_true", help="Run without microphone or speech services")
    parser.add_argument("--data-dir", type=Path, default=Path.home() / ".jarvis")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    try:
        assistant = Assistant(Store(args.data_dir))
        if args.text:
            run_text(assistant)
        else:
            run_voice(assistant)
    except (ImportError, OSError, RuntimeError) as error:
        parser.exit(1, f"Startup failed: {error}. Try --text or install requirements.\n")
    except KeyboardInterrupt:
        print("\nGoodbye.")


if __name__ == "__main__":
    main()
