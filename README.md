# Manjaro Alarm Clock ⏰💤

## The Origin Story
I was feeling tired due to long hours of writing code and needed a mini break. You know, the kind of break you get from just a 20-minute power nap that rejuvenates you back to peak productivity. 

So I decided to set an alarm that would wake me up after a few minutes... but wait. It dawned on me that on my Linux Manjaro system, I had never actually installed an alarm clock, or at least a timer or something of the sort. That got me thinking: *Why can't I just write my own? Make my own?* 

I decided to build my own alarm clock from scratch. Here is V1 of it!

## Features 🚀
- **Sleep-Resilient (`rtcwake` Integration):** This isn't just a regular software timer. By directly communicating with the Linux system's real-time hardware clock via `rtcwake`, the app ensures your laptop physically wakes up from suspend/sleep mode when the alarm goes off.
- **Custom Audio Playback:** Uses `mpg123` to loop a custom `.mp3` ringtone smoothly in the background.
- **System Tray Integration:** Close the main window to focus on work; the app shrinks quietly into the Manjaro system tray and keeps ticking without cluttering your taskbar.
- **Aesthetic Dark Mode UI:** A gorgeous, minimalist dark theme featuring a customized, bundled handwriting font (`Comic Neue`) to keep things personal and casual.
- **Native Desktop App:** Installs perfectly into the Manjaro application launcher with a standard clock icon, behaving like any other native Linux app.

## Tech Stack 🛠️
- **Language:** Python 3
- **GUI Framework:** PyQt6 (for the interface, QTimer, and System Tray integration)
- **Audio:** `mpg123` (lightweight command-line audio player)
- **System Level:** `rtcwake` (Linux hardware clock wakeup), `sudoers` (for passwordless execution), and `.desktop` entries for system integration.

## Installation & Setup 💻

### 1. Prerequisites
Ensure you have the required audio player installed on your Manjaro/Arch system:
```bash
sudo pacman -S mpg123
```

### 2. Configure Passwordless Wake
To allow the app to set the hardware clock without interrupting you for a `sudo` password every time you set an alarm, add this rule:
```bash
echo "$USER ALL=(ALL) NOPASSWD: /usr/bin/rtcwake" | sudo tee /etc/sudoers.d/rtcwake_nopasswd
```

### 3. Setup the Python Environment
```bash
git clone <your-repo-url>
cd clock_app
python3 -m venv venv
source venv/bin/activate
pip install PyQt6
```

### 4. Install the Desktop Shortcut
To make the app appear in your system launcher so you can pin it to your taskbar:
```bash
mkdir -p ~/.local/share/applications
cp clock_app.desktop ~/.local/share/applications/
update-desktop-database ~/.local/share/applications/
```

## How to Use
1. Launch **"Manjaro Alarm Clock"** from your application menu.
2. Set your desired wake-up time.
3. Click **Set Alarm**.
4. Close your laptop lid or manually put the system to sleep.
5. Wake up rejuvenated! When the laptop turns itself on and the alarm rings, simply hit **STOP ALARM**.

---
*Built with ❤️ (and a need for a nap) on Linux Manjaro.*
