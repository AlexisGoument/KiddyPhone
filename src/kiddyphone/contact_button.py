from gpiozero import LED, Button

from kiddyphone.sound_engine import sound_engine
from kiddyphone.telegram import telegram


class ContactButton:
    def __init__(self, contact: str, chat_id: str, button_pin: int, led_pin: int):
        # Seuil de bascule : 0.6 seconde sépare l'appui bref de l'appui long
        self.button = Button(button_pin, bounce_time=0.05, hold_time=0.6)
        self.led = LED(led_pin)
        self.contact = contact
        self.chat_id = chat_id

        self.button.when_held = lambda: sound_engine.start_recording_message(self.contact)
        self.button.when_released = lambda: self._release_button()
    
    def _release_button(self):
        if sound_engine.is_recording:
            sound_engine.stop_recording_message()
            telegram.send_voice_message(self.contact)
        else:
            self.led.off()
            sound_engine.play_last_received_message_from(self.contact)