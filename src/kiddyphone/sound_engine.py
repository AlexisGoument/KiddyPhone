import logging
import signal
import subprocess
import time
from pathlib import Path

from kiddyphone.config import get_config


class SoundEngine:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config = get_config()
        self.is_recording = False
        self.recording_process: subprocess.Popen | None = None

    def __play_sound(self, file_path: str):
        try:
            subprocess.run(
                ["mpv", "--no-video", "--audio-device=alsa/plughw:1,0", file_path],
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            self.logger.error(
                "Error occurred while playing sound %s: %s", file_path, exc
            )

    def __play_start_recording_sound(self):
        self.is_recording = True
        self.__play_sound("start_recording.wav")

    def __play_stop_recording_sound(self):
        self.__play_sound("stop_recording.wav")
        self.is_recording = False

    def play_last_received_message_from(self, contact: str):
        file_path = self.config.working_dir / f"{contact}_received.ogg"
        self.__play_sound(str(file_path))

    def start_recording_message(self, contact: str):
        self.logger.info("Start recording message for %s", contact)
        message_path = self.config.working_dir / f"{contact}_recorded.ogg"

        self.recording_process = self.__record_raw_audio()
        self.encoding_process = self.__encode_to_ogg_opus(message_path)
        if self.recording_process.stdout:
            self.recording_process.stdout.close()  # Allow arecord to receive SIGPIPE properly when it stops

        self.is_recording = True
        self.__play_start_recording_sound()

    def __record_raw_audio(self) -> subprocess.Popen:
        return subprocess.Popen(
            [
                "arecord",
                "-D",
                "plughw:1,0",
                "-f",
                "S16_LE",
                "-r",
                "48000",
                "-c",
                "1",
                "-t",
                "raw",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )

    def __encode_to_ogg_opus(self, message_path: Path) -> subprocess.Popen:
        return subprocess.Popen(
            [
                "ffmpeg",
                "-y",
                "-f",
                "s16le",
                "-ar",
                "48000",
                "-ac",
                "1",
                "-i",
                "-",
                "-c:a",
                "libopus",
                "-b:a",
                "24k",
                message_path,
            ],
            stdin=self.recording_process.stdout,  # ty: ignore[missing-union-attribute]
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def stop_recording_message(self):
        if self.is_recording and self.recording_process:
            self.logger.info("Stop recording message")
            self.__play_stop_recording_sound()
            time.sleep(
                0.2
            )  # Avoid cutting the end of the message if the child releases the button too quickly
            self.recording_process.send_signal(signal.SIGINT)
            self.recording_process.wait(
                timeout=2
            )  # Give max 2s for the process to finish recording raw file
            self.encoding_process.wait(
                timeout=2
            )  # Give max 2s for the process to finish encoding OGG file
            self.is_recording = False
            self.recording_process = None
        else:
            self.logger.warning("No recording in progress to stop.")


sound_engine = SoundEngine()
