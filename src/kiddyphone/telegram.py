import logging

import requests

from kiddyphone.config import get_config


class Telegram:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config = get_config()
    
    def send_voice_message(self, contact: str):
        voice_message_path = self.config.working_dir / f"{contact}_recorded.wav"
        url = f"https://api.telegram.org/bot{self.config.token}/sendVoice"
        self.logger.info("Sending voice message to %s via Telegram...", contact)
        with open(voice_message_path, "rb") as audio:
            response = requests.post(
                url,
                data={"chat_id": self.config.chat_id, "caption": "Test depuis le Pi Zero !"},
                files={"voice": audio},
            )

        self.logger.info("Response HTTP status : %s", response.status_code)
        self.logger.info("Response : %s", response.json())

telegram = Telegram()