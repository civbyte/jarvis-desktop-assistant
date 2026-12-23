# JARVIS — Desktop Assistant

A Python desktop automation project from CivByte. JARVIS turns explicit voice or keyboard commands into desktop actions and keeps a simple local memory.

## Project overview

**Challenge:** Routine desktop tasks often require switching between apps, remembering notes, and looking up system information.

**Solution:** Jarvis provides a small command vocabulary for day-to-day desktop actions. The voice interface uses speech recognition; the text mode lets users run many of the same commands without a microphone.

**Engineering decisions:** The command router is separated from system actions and storage. Application launches use a fixed allowlist rather than arbitrary shell commands. Local memory writes are protected from partial updates.

**Demonstrated result:** The recorded text-mode run below saves and retrieves a name, note, and reminder using sample data. No customer data or private files are included.

![Recorded text-mode demonstration of Jarvis](demo-terminal.png)

[Raw recorded output](demo-output.txt)

## Features

- Voice recognition and spoken responses, with a keyboard-only alternative.
- Allowlisted Windows applications, common folders and websites.
- Local memory for names, preferences and arbitrary key/value facts.
- Notes and reminder lists, saved locally.
- Date/time, system metrics and local screenshots.

## Getting started

Python 3.10+ is required. Windows is the primary target for desktop actions.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Voice mode requires a working microphone and internet access. Say **Jarvis, open calculator**, for example. For a dependency-free command and storage demo:

```powershell
python main.py --text
```

| Command | Result |
| --- | --- |
| `open calculator` | Launches the Windows Calculator |
| `open github` | Opens GitHub in the default browser |
| `my name is Alex` | Stores a name locally |
| `what is my name` | Recalls the stored name |
| `take note Review project` | Saves a note |
| `remind me Review the report at 5` | Adds a reminder to the list |
| `show reminders` | Lists saved reminders |
| `cpu usage` | Reports CPU utilization |
| `help` | Lists supported commands |

## Design

- `main.py` — command routing, desktop adapters, voice/text interfaces.
- `memory.py` — persistent JSON memory and text lists.
- `test_jarvis.py` — automated tests for command routing and persistence.

The command router is separate from the microphone and desktop so the core can be tested without hardware.

## Testing

```bash
python -m unittest -v
```

The core command tests and text-mode smoke test were run on Linux. Windows microphone, speech engine, application launching and screenshots need hardware-specific verification.

## Privacy and limitations

Voice recognition sends recorded speech to Google's online recognition service. Text commands do not use it. Local notes, memory and screenshots are saved under `~/.jarvis` (or a directory supplied through `--data-dir`) and are not encrypted; avoid storing secrets. Reminders are persistent list entries, not timed notifications. The assistant recognizes a defined command vocabulary rather than generating arbitrary responses. This is a desktop automation prototype.

Original project by Rihan Khan (CivByte); the portfolio version includes an AI-assisted code cleanup, documentation and tests.

**CivByte:** https://civbyte.online
