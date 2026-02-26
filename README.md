# 🐱 WhatsApp Purr

Custom notification sounds for WhatsApp Desktop on macOS.

Replace WhatsApp's default notification sound with any macOS system sound (or your own audio file) — without modifying WhatsApp itself.

## How it works

WhatsApp Desktop's app bundle is integrity-checked and code-signed, so you can't simply swap out the sound file. WhatsApp Purr takes a different approach:

1. You mute WhatsApp's built-in notification sound at the macOS level
2. A lightweight background process polls macOS's unified log every 2 seconds
3. When a new WhatsApp notification is detected (each message gets a unique ID), it plays your chosen sound via `afplay`

The tool matches `Adding notification request` entries from WhatsApp's process in the macOS log store — one entry per actual message, not per conversation. This means you get a sound for every individual message, not just when a new chat thread appears.

**Resource usage:** Near-zero. A single Python process polling every 2 seconds. No daemons, no Electron, no browser extensions.

## Install

```bash
git clone https://github.com/hendrillara/purr.git
cd purr
bash install.sh
```

The installer will walk you through:
- Picking a notification sound (any macOS system sound or a custom file)
- Setting the cooldown between sounds
- Setting the poll interval
- Enabling/disabling auto-start on login
- Enabling/disabling auto-restart on crash

## After installing

**Important:** Mute WhatsApp's built-in notification sound to avoid hearing both:

1. Open **System Settings → Notifications → WhatsApp**
2. Turn **OFF** "Play sound for notifications"
3. Keep banners and badges **ON**

## Customization

All settings live in a single config file:

```
~/.config/whatsapp-purr/config.json
```

Changes apply live — no restart needed. Just save the file and the new settings take effect within a few seconds.

### Config options

```json
{
  "sound": "/System/Library/Sounds/Purr.aiff",
  "cooldown": 0,
  "poll": 2,
  "enabled": true
}
```

| Key | Description | Default |
|-----|-------------|---------|
| `sound` | Path to the sound file (`afplay` supports `.aiff`, `.mp3`, `.wav`, `.m4a`, etc.) | `Purr.aiff` |
| `cooldown` | Minimum seconds between sounds. `0` = every message plays a sound. | `0` |
| `poll` | How often the log is checked, in seconds. Lower = faster but slightly more CPU. | `2` |
| `enabled` | Set to `false` to pause without unloading the agent. | `true` |

### Change the sound

Edit `~/.config/whatsapp-purr/config.json` and change the `sound` value:

```bash
nano ~/.config/whatsapp-purr/config.json
```

To see all available macOS system sounds:

```bash
python3 ~/.local/bin/whatsapp-purr.py --list-sounds
```

### Cooldown examples

```json
"cooldown": 0        // every message (default)
"cooldown": 0.5      // max 2 sounds per second
"cooldown": 5        // one sound per 5 seconds
```

### Poll interval examples

```json
"poll": 1    // check every second (faster, slightly more CPU)
"poll": 2    // check every 2 seconds (default)
"poll": 5    // check every 5 seconds (lighter, more delay)
```

### Auto-start on login

Controlled by `RunAtLoad` in the LaunchAgent plist. The installer asks you during setup. To change later:

```bash
nano ~/Library/LaunchAgents/com.user.whatsapp-purr.plist
```

### Auto-restart on crash

Controlled by `KeepAlive` in the LaunchAgent plist. When enabled, macOS will automatically restart the process if it exits unexpectedly.

## Commands

```bash
# Stop
launchctl unload ~/Library/LaunchAgents/com.user.whatsapp-purr.plist

# Start
launchctl load ~/Library/LaunchAgents/com.user.whatsapp-purr.plist

# Check status
launchctl list | grep whatsapp-purr

# View current config
python3 ~/.local/bin/whatsapp-purr.py --config

# List available sounds
python3 ~/.local/bin/whatsapp-purr.py --list-sounds

# View logs
cat /tmp/whatsapp-purr.log

# Run manually (for testing)
python3 ~/.local/bin/whatsapp-purr.py
```

## Uninstall

```bash
bash uninstall.sh
```

Then re-enable WhatsApp's notification sound in **System Settings → Notifications → WhatsApp**.

## Requirements

- macOS (tested on macOS 26 Tahoe, should work on Ventura+)
- Python 3 (included with Xcode Command Line Tools)
- WhatsApp Desktop (App Store or direct download — both work)

## Available macOS sounds

| Sound | Vibe |
|-------|------|
| Basso | Deep error tone |
| Blow | Soft breath |
| Bottle | Bubbly pop |
| Frog | Ribbit |
| Funk | Alert-like |
| Glass | Classic chime |
| Hero | Uplifting, pleasant |
| Morse | Dot-dash |
| Ping | Clean, short |
| Pop | Quick snap |
| Purr | Gentle rumble (default) |
| Sosumi | Classic Mac |
| Submarine | Deep sonar |
| Tink | Subtle tap |

## License

MIT
