import logging
from dataclasses import dataclass
from typing import Any, NewType, NotRequired, TypedDict

import requests

from kiddyphone.config import get_config
from kiddyphone.contact_button import ContactButton

MessageId = NewType("MessageId", int)
UpdateId = NewType("UpdateId", int)
UserId = NewType("UserId", int)
ChatId = NewType("ChatId", int)

@dataclass(frozen=True)
class TelegramUser:
    id: UserId
    first_name: str

TelegramVoice = TypedDict(
    "TelegramVoice",
    {
        "file_id": str
    }
)

TelegramChat = TypedDict(
    "TelegramChat",
    {
        "id": ChatId
    }
)

MessageUpdate = TypedDict(
    "MessageUpdate",
    {
        "message_id": MessageId,
        "from": NotRequired[TelegramUser],
        "voice": NotRequired[TelegramVoice],
        "chat": NotRequired[TelegramChat]
    }
)

@dataclass(frozen=True)
class TelegramUpdate:
    update_id: UpdateId
    message: MessageUpdate | None

@dataclass(frozen=True)
class TelegramResponse:
    ok: bool
    result: list[TelegramUpdate]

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

    def request_updates(self, offset: int) -> list[TelegramUpdate]:
        url = f"https://api.telegram.org/bot{self.config.token}/getUpdates"
        response: TelegramResponse = requests.get(url, params={"offset": offset, "timeout": 30}, timeout=35).json()
        if response.ok:
            return response.result
        return []

    def get_new_messages(self, contact_buttons: list[ContactButton]):
        last_received_message_id = -1
        while True:
            try:
                results = self.request_updates(last_received_message_id + 1)
                for result in results:
                    message = result.get("message", {})
                    sender_id = message.get("chat", {}).get("id")
                    last_received_message_id = result["update_id"]
                    is_voice_message = "voice" in message

                    if is_voice_message:
                        contact_message = {
                            "id": result["update_id"],
                            "message": message,
                            "sender_id": sender_id,
                            "file_id": message.get("voice", {}).get("file_id"),
                        }
                        contact_button = next((btn for btn in contact_buttons if btn.chat_id == sender_id), None)
                        if contact_button:
                            self.logger.info("New voice message received from %s", contact_button.contact)
                            self.download_voice_message(contact_message, contact_button.contact)
            except Exception as e:
                self.logger.error(f"Get Telegram messages failed : {e}")

telegram = Telegram()