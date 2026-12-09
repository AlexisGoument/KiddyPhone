import logging
from signal import pause

from gpiozero import Button

from kiddyphone.sound_engine import sound_engine
from kiddyphone.telegram import send_voice_message

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def main() -> None:
    # Seuil de bascule : 0.6 seconde sépare l'appui bref de l'appui long
    btn_papa = Button(17, bounce_time=0.05, hold_time=0.6)

    # Liaison des événements
    btn_papa.when_held = lambda: sound_engine.start_recording_message("Papa")
    btn_papa.when_released = lambda: release_button("Papa")

    pause()


def release_button(contact: str):
    if sound_engine.is_recording:
        sound_engine.stop_recording_message()
        send_voice_message(contact)
    else:
        sound_engine.play_last_received_message_from(contact)
