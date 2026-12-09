import logging

import requests

logger = logging.getLogger(__name__)


# Remplacez par vos identifiants obtenus via @BotFather et @userinfobot
TOKEN = "VOTRE_TOKEN_BOT_TELEGRAM"
CHAT_ID = "VOTRE_CHAT_ID"

def send_voice_message(contact: str):
    voice_message_path = f"/tmp/{contact}.wav"
    url = f"https://api.telegram.org/bot{TOKEN}/sendVoice"
    logger.info("Sending voice message to %s via Telegram...", contact)
    with open(voice_message_path, "rb") as audio:
        response = requests.post(url, data={"chat_id": CHAT_ID, "caption": "Test depuis le Pi Zero !"}, files={"voice": audio})

    logger.info("Response HTTP status : %s", response.status_code)
    logger.info("Response : %s", response.json())