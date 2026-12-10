import logging
import threading
from signal import pause

from kiddyphone.config import get_config
from kiddyphone.contact_button import ContactButton
from kiddyphone.telegram import telegram

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
config = get_config()

def main() -> None:
    btn_papa = ContactButton(contact="Papa", chat_id=config.chat_id, button_pin=17, led_pin=5)
    listen_for_telegram_messages([btn_papa])
    pause()

def listen_for_telegram_messages(contact_buttons: list[ContactButton]) -> None:
    threading.Thread(target=telegram.get_new_messages, args=(contact_buttons,), daemon=True).start()