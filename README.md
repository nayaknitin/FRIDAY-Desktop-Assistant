
# F.R.I.D.A.Y. — Intelligent Desktop Assistant

A Python-based desktop voice assistant designed to
provide hands-free computer interaction, system
monitoring and everyday task automation through
a futuristic graphical interface.

## Project Overview

## Application Preview

![F.R.I.D.A.Y. Dashboard](assets/dashboard.png)

The desktop interface features an animated intelligence
core, real-time system monitoring, interactive command
processing and integrated voice controls.

*Screenshot captured during successful testing on an
Apple Silicon MacBook Air.*


## Key Features

- Futuristic desktop interface with animated
  holographic graphics.
- Voice recognition and text-based commands.
- Native text-to-speech with voice selection
  and adjustable speaking speed.
- Real-time CPU, memory and battery monitoring.
- Network interface status monitoring.
- Application launching and web search.
- Safe mathematical expression evaluation.
- Multithreaded command execution.
- Local conversation history using SQLite.
- Persistent user preferences.
- Operating system detection.
- Windows installation and launch scripts.
- Automated unit testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Application development |
| PySide6 | Desktop GUI |
| Qt QPainter | Animated graphics |
| Qt QThreadPool | Background task execution |
| SpeechRecognition | Speech-to-text |
| PyAudio | Microphone input |
| Native OS Speech | Text-to-speech |
| SQLite | Local database |
| psutil | System monitoring |
| unittest | Automated testing |
| QSettings | Persistent preferences |

## System Architecture

    Voice Input / Text Input
               |
               v
        Assistant Engine
               |
               v
        Command Router
               |
       +-------+-------+
       |       |       |
     System   Web    Calculator
     Control Search    Module
       |       |       |
       +-------+-------+
               |
               v
       Response Processing
               |
       +-------+-------+
       |               |
    GUI Output    Text-to-Speech

Background workers handle recognition and
command execution to maintain GUI responsiveness.

## Project Structure

    friday/
    ├── core/
    │   ├── assistant.py
    │   ├── command_router.py
    │   ├── speech_to_text.py
    │   ├── text_to_speech.py
    │   ├── state_manager.py
    │   └── workers.py
    ├── modules/
    │   ├── system_control.py
    │   ├── calculator.py
    │   └── web_search.py
    ├── database/
    │   └── history.py
    ├── ui/
    │   ├── dashboard.py
    │   ├── hologram.py
    │   ├── settings.py
    │   └── styles.py
    ├── tests/
    ├── assets/
    ├── main.py
    ├── requirements.txt
    ├── install.bat
    ├── launch.bat
    └── README.md

## Assistant States

The graphical interface responds dynamically
to the assistant's current operating state:

- IDLE: Waiting for user input.
- LISTENING: Capturing or recognizing speech.
- THINKING: Processing a command.
- SPEAKING: Delivering a spoken response.
- ERROR: Reporting an unsuccessful operation.

## Example Commands

    Hello Friday
    What is my battery percentage?
    What is the CPU usage?
    What is my RAM usage?
    What time is it?
    Calculate 25 times 4
    Open Chrome
    Open browser
    Search Google for Python tutorials
    Help

Available applications depend on the operating
system and installed software.

## Installation on Windows

### Requirements

- Windows 10 or 11
- Python 3.11 with the Python launcher
- Internet connection for initial setup
- Microphone for voice interaction

### Installation

1. Extract the project ZIP.
2. Open the extracted friday folder.
3. Double-click install.bat.
4. Wait for dependency installation to complete.
5. Double-click launch.bat.

## Installation on macOS

Create a Python 3.11 virtual environment and
install the dependencies:

    python3.11 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

Install PortAudio before installing dependencies
if PyAudio installation fails.

On Apple Silicon, install native FLAC if required:

    brew install flac

Launch the application:

    python main.py

## Testing and Validation

Run automated tests using:

    python -m unittest discover -s tests -v

Validation completed:

- 11 out of 11 automated unit tests passed
  on macOS.
- Python syntax verification passed.
- Desktop dashboard launched successfully
  on an Apple Silicon Mac.
- Microphone recognition verified on macOS.
- ZIP distribution integrity verified.

Windows-specific implementations have been
added, but native Windows runtime testing
is pending.

## Privacy and Security

- Conversation history is disabled by default.
- When enabled, history is stored locally.
- Microphone activation is user-controlled.
- Online speech recognition sends captured
  audio to Google's recognition service.
- Application launching uses an allowlist.
- Mathematical expressions are evaluated
  without unrestricted Python eval().
- No LLM API or API key is currently required.

## Current Limitations

- Internet access is required for online
  speech recognition.
- Available voices depend on the operating
  system and installed speech engines.
- Command understanding is primarily based
  on predefined English command patterns.
- Network monitoring indicates interface
  activity rather than internet reachability.
- Speech animation is state-driven rather
  than synchronized with audio amplitude.
- Cancelling a background operation discards
  its result but may not interrupt execution.
- Native Windows testing remains pending.

## Future Development

- Local language model integration.
- Natural language command understanding.
- Intelligent browser automation.
- Context-aware conversation management.
- Offline speech recognition.
- Advanced productivity tools.
- Additional operating system integrations.
- Standalone executable distribution.

## Development Status

Phase 1: Existing project analysis — Completed
Phase 2: Modular architecture — Completed
Phase 3: Core assistant engine — Completed
Phase 4: Desktop dashboard — Completed
Windows compatibility — Implemented, testing pending
Advanced AI integration — Planned

---

F.R.I.D.A.Y. is an ongoing personal development
project focused on practical software engineering,
desktop automation and intelligent human-computer
interaction.
