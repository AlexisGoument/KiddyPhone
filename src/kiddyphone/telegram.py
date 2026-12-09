import logging

import requests

from kiddyphone.config import get_config

logger = logging.getLogger(__name__)
config = get_config()


def send_voice_message(contact: str):
    voice_message_path = config.working_dir / f"{contact}_recorded.wav"
    url = f"https://api.telegram.org/bot{config.token}/sendVoice"
    logger.info("Sending voice message to %s via Telegram...", contact)
    with open(voice_message_path, "rb") as audio:
        response = requests.post(
            url,
            data={"chat_id": config.chat_id, "caption": "Test depuis le Pi Zero !"},
            files={"voice": audio},
        )

    logger.info("Response HTTP status : %s", response.status_code)
    logger.info("Response : %s", response.json())
