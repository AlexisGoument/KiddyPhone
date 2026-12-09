# 📞 KiddyPhone

**KiddyPhone** is a screen-free connected telephone designed for children, inspired by retro telephone booths. It allows a child to easily exchange voice messages with their loved ones (Dad, Mom, Grandpa, Grandma...) via **Telegram**, simply by picking up a handset and pressing illuminated arcade buttons.

## ✨ Features

* **100% Screen-Free:** Physical and intuitive interface tailored for young children.
* **4 Direct Contacts:** Front panel equipped with 4 illuminated buttons (1 button per relative: Dad, Mom, Grandpa, Grandma).
* **"1 Button = 2 Actions" Ergonomics:**
  * **Short press (< 0.6s):** Plays the latest voice message received from that contact (turns off the notification LED).
  * **Long press (> 0.6s):** Records a voice message (accompanied by start/end beeps) and automatically sends it via Telegram upon release.
* **Visual Notifications:** The built-in button LED blinks when a new voice message is waiting to be heard, and stays solid while recording.
* **Simple Telegram Integration:** Uses a single dedicated Telegram bot to send and receive voice messages with family members.

## 🛠️ Required Hardware (BOM)

* **Motherboard:** Raspberry Pi Zero 2 WH (with pre-soldered male GPIO headers)
* **Storage:** 16 GB or 32 GB Micro-SD card (Class 10 / A1)
* **Power Supply:** Official Raspberry Pi 5V / 2.5A power supply (Micro-USB)
* **Audio:**
  * Retro handset with 3.5 mm Jack plug (4-pole TRRS)
  * 3.5 mm TRRS female to 2× TRS male splitter cable (mic / headphone) *(or a direct USB-A to 4-pole TRRS sound card adapter)*
  * Mini USB-A sound card (ALSA-compatible C-Media chipset)
  * Flexible Micro-USB male to USB-A female OTG adapter cable
* **Interface & Controls:**
  * 4× 24 mm illuminated arcade buttons with built-in **5V** LED (2.8 mm terminals)
  * 8× individual Dupont female to 2.8 mm female spade cables (4 switches + 4 LEDs)
  * 1× daisy-chain ground cable (Dupont female to 9× 2.8 mm terminals)
* **Enclosure:** V1 prototype housing made of double-wall corrugated cardboard (4–5 mm), followed by a final wooden/plywood enclosure.

## 🔌 GPIO Wiring Plan

The arcade buttons feature a 5V LED with a built-in resistor: they can be driven directly at 3.3V by the Raspberry Pi's GPIO pins. All grounds (`GND`) are daisy-chained together onto a single GND pin.

| Contact | Switch Pin (Signal) | LED Pin (+) | Ground (GND) |
| :--- | :--- | :--- | :--- |
| **Contact 1 (Dad)** | `GPIO 17` | `GPIO 5` | `GND` (chained) |
| **Contact 2 (Mom)** | `GPIO 27` | `GPIO 6` | `GND` (chained) |
| **Contact 3 (Grandpa)** | `GPIO 22` | `GPIO 13` | `GND` (chained) |
| **Contact 4 (Grandma)** | `GPIO 23` | `GPIO 19` | `GND` (chained) |

## 🚀 Installation and Setup

### 1. System Preparation (Raspberry Pi OS Lite)

1. Flash **Raspberry Pi OS Lite (64-bit)** onto the Micro-SD card using *Raspberry Pi Imager*.
2. Preconfigure the Wi-Fi network and enable **SSH** access before writing the image.
3. Boot the Raspberry Pi and connect via SSH:

   ```bash
   ssh pi@telephone.local
   ```

### 2. Installing System Dependencies

Update the system and install audio tools (`alsa-utils`, `ffmpeg`) and the system-level GPIO library:

```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y python3-lgpio alsa-utils ffmpeg curl
```

### 3. Testing the USB Sound Card

Verify USB sound card detection and test the handset:

```bash
arecord -l && aplay -l
arecord -D plughw:1,0 -f cd -d 5 test.wav && aplay -D plughw:1,0 test.wav
```

*(Use `alsamixer` + `F6` key to adjust speaker output volume and microphone gain).*

### 4. Telegram Configuration

1. Open Telegram and message **@BotFather** to create a bot using the `/newbot` command, and save its **API Token**.
2. Each recipient (Dad, Mom, Grandpa, Grandma) must search for your bot and send `/start` to authorize message delivery.
3. Retrieve each relative's **Chat ID** via **@userinfobot**.

### 5. Setting up Python Dependencies with uv

1. Clone or navigate to the project directory:

   ```bash
   cd ~/kiddyphone
   ```

2. Install `uv`:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   source ~/.local/bin/env
   ```

3. Create the project virtual environment with access to system-installed Python packages:

   ```bash
   uv venv --system-site-packages --python /usr/bin/python3
   uv sync
   ```

   Dependencies are declared in `pyproject.toml` and locked in `uv.lock`. Re-run `uv sync` after changing dependencies.

4. Copy the example configuration file and set the audio directory, Telegram Bot Token, and Chat ID:

   ```bash
   cp config.example.json config.json
   nano config.json
   ```

   Set `WORKING_DIR` to the directory used for audio files, `TOKEN` to your bot token, and `CHAT_ID` to the recipient's chat ID. The application loads `config.json` from the project root.

5. Start the application:

   ```bash
   uv run python main.py
   ```

## 📁 Project Structure

```text
kiddyphone/
├── .venv/                  # uv-managed Python virtual environment
├── README.md               # Project documentation
├── pyproject.toml          # Project metadata and Python dependencies
├── uv.lock                 # Reproducible dependency lock file
├── config.example.json     # Configuration template (audio directory and Telegram credentials)
├── config.json             # Active configuration (ignored by git)
├── main.py                 # Main script (GPIO handling, audio, and Telegram API)
├── sounds/                 # System sounds (recording start/end beeps)
│   ├── start_beep.wav
│   └── end_beep.wav
└── received_messages/      # Local cache of the latest received voice messages (.wav)
```

## ⚙️ Auto-start on Boot (Systemd)

To have KiddyPhone start automatically upon power-up using the uv-managed environment:

1. Create a service file `/etc/systemd/system/kiddyphone.service`:

   ```ini
   [Unit]
   Description=KiddyPhone Telegram Messenger Service
   After=network-online.target sound.target
   Wants=network-online.target

   [Service]
   ExecStart=/home/pi/.local/bin/uv run python main.py
   WorkingDirectory=/home/pi/kiddyphone
   StandardOutput=inherit
   StandardError=inherit
   Restart=always
   User=pi

   [Install]
   WantedBy=multi-user.target
   ```

2. Enable and start the service:

   ```bash
   sudo systemctl enable kiddyphone.service
   sudo systemctl start kiddyphone.service
   ```

## 📝 Roadmap

* [x] Hardware validation and Telegram API testing
* [ ] Assembly of V1 prototype enclosure in double-wall corrugated cardboard (4 buttons)
* [ ] Writing the complete `main.py` script (Telegram polling + GPIO interrupts)
* [ ] Building the final wooden telephone-booth style enclosure
* [ ] Future expansion: upgrade to 2 children (8 buttons + 2nd Telegram bot)