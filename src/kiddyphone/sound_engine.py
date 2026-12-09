import logging
import signal
import subprocess
import time

WORKING_DIR = "/tmp"

class SoundEngine:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_recording = False
        self.recording_process: subprocess.Popen | None = None

    def play_sound(self, file_path: str):
        try:
            subprocess.run(["aplay", "-q", file_path], check=True)
        except subprocess.CalledProcessError as exc:
            self.logger.error("Error occurred while playing sound %s: %s", file_path, exc)

    def play_start_recording_sound(self):
        self.is_recording = True
        self.play_sound("start_recording.wav")

    def play_stop_recording_sound(self):
        self.play_sound("stop_recording.wav")
        self.is_recording = False

    def play_last_received_message_from(self, contact: str):
        self.play_sound(f"{WORKING_DIR}/{contact}_received.wav")

    def start_recording_message(self, contact: str):
        self.logger.info("Start recording message for %s", contact)
        self.is_recording = True
        self.recording_process = subprocess.Popen(["arecord", "-f", "cd", "-t", "wav", f"{WORKING_DIR}/{contact}_recorded.wav"])
        self.play_start_recording_sound()

    def stop_recording_message(self):
        if self.is_recording and self.recording_process:
            self.logger.info("Stop recording message")
            self.play_stop_recording_sound()
            time.sleep(0.2) #Avoid cutting the end of the message if the child releases the button too quickly
            self.recording_process.send_signal(signal.SIGINT)
            self.recording_process.wait(timeout=2) #Give 2s for the process to finish writing WAV file
            self.is_recording = False
            self.recording_process = None
        else:
            self.logger.warning("No recording in progress to stop.")

sound_engine = SoundEngine()