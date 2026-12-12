
import os
import re
import sys
import json
import base64
import subprocess

from PySide6.QtCore import QObject, QProcess, Signal


class TextToSpeech(QObject):

    finished = Signal()
    failed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.process = QProcess(self)

        self.process.finished.connect(self._finished)
        self.process.errorOccurred.connect(self._error)

        self.active = False
        self.cancelled = False
        self.voice = None
        self.voices = []
        self.rate = 175

        self.platform = sys.platform

        self.load_voices()

    def load_voices(self):

        try:

            if self.platform == "darwin":

                listing = subprocess.run(
                    ["/usr/bin/say", "-v", "?"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=True
                ).stdout

                names = {
                    m.group(1).strip()
                    for line in listing.splitlines()
                    if (
                        m := re.match(
                            r"^(.+?)\s+[a-z]{2,3}_[A-Z]{2}\s+#",
                            line
                        )
                    )
                }

                self.voices = sorted(names)

                preferred = [
                    "Samantha",
                    "Veena",
                    "Karen",
                    "Serena"
                ]

            elif self.platform == "win32":

                script = """
                Add-Type -AssemblyName System.Speech
                $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
                $speaker.GetInstalledVoices() |
                    Where-Object { $_.Enabled } |
                    ForEach-Object {
                        $_.VoiceInfo.Name
                    }
                $speaker.Dispose()
                """

                listing = subprocess.run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-NonInteractive",
                        "-Command",
                        script
                    ],
                    capture_output=True,
                    text=True,
                    timeout=15,
                    check=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                ).stdout

                self.voices = sorted({
                    line.strip()
                    for line in listing.splitlines()
                    if line.strip()
                })

                preferred = [
                    "Microsoft Zira Desktop",
                    "Microsoft Zira",
                    "Microsoft Hazel Desktop",
                    "Microsoft Heera Desktop"
                ]

            else:
                return

            requested = os.environ.get(
                "FRIDAY_VOICE", ""
            )

            candidates = [requested] + preferred

            self.voice = next(
                (
                    voice
                    for voice in candidates
                    if voice in self.voices
                ),
                self.voices[0] if self.voices else None
            )

        except (OSError, subprocess.SubprocessError):

            self.voices = []
            self.voice = None

    def speak(self, text):

        if self.active:
            raise RuntimeError(
                "Speech is already active."
            )

        if not self.voice:
            self.failed.emit(
                "No supported voice available."
            )
            return

        self.cancelled = False
        self.active = True

        if self.platform == "darwin":

            self.process.start(
                "/usr/bin/say",
                [
                    "-v", self.voice,
                    "-r", str(self.rate),
                    "--", str(text)
                ]
            )

        elif self.platform == "win32":

            windows_rate = max(
                -10,
                min(10, round((self.rate - 175) / 12.5))
            )

            payload = json.dumps({
                "voice": self.voice,
                "text": str(text),
                "rate": windows_rate
            })

            encoded = base64.b64encode(
                payload.encode("utf-8")
            ).decode("ascii")

            script = """
            $ErrorActionPreference = 'Stop'

            Add-Type -AssemblyName System.Speech

            $json = [System.Text.Encoding]::UTF8.GetString(
                [System.Convert]::FromBase64String('%s')
            )

            $data = $json | ConvertFrom-Json

            $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer

            try {
                $speaker.SelectVoice([string]$data.voice)
                $speaker.Rate = [int]$data.rate
                $speaker.Volume = 100
                $speaker.Speak([string]$data.text)
            }
            finally {
                $speaker.Dispose()
            }
            """ % encoded

            command = base64.b64encode(
                script.encode("utf-16-le")
            ).decode("ascii")

            self.process.start(
                "powershell.exe",
                [
                    "-NoProfile",
                    "-NonInteractive",
                    "-EncodedCommand",
                    command
                ]
            )

        else:

            self.active = False

            self.failed.emit(
                "Unsupported operating system."
            )

    def stop(self):

        if self.active:

            self.cancelled = True
            self.process.kill()

    def _finished(self, code, status):

        if not self.active:
            return

        self.active = False

        if self.cancelled or (
            code == 0
            and status == QProcess.ExitStatus.NormalExit
        ):

            self.finished.emit()

        else:

            self.failed.emit(
                "Speech synthesis failed."
            )

    def _error(self, error):

        if (
            self.active
            and error == QProcess.ProcessError.FailedToStart
        ):

            self.active = False

            self.failed.emit(
                "Could not start speech synthesis."
            )
