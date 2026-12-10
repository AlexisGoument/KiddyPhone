import logging
from signal import pause

from kiddyphone.contact_button import ContactButton

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def main() -> None:
    btn_papa = ContactButton(contact="Papa", button_pin=17, led_pin=5)


    pause()


