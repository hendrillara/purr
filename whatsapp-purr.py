#!/usr/bin/env python3
"""
WhatsApp Purr — Custom notification sounds for WhatsApp Desktop on macOS.
https://github.com/hendrillara/purr
"""
import argparse, json, subprocess, re, time, sys, os

DEFAULT_SOUND = "/System/Library/Sounds/Purr.aiff"
DEFAULT_COOLDOWN = 0
DEFAULT_POLL = 2
CONFIG_PATH = os.path.expanduser("~/.config/whatsapp-purr/config.json")

PREDICATE = (
    'process == "WhatsApp"'
    ' AND composedMessage CONTAINS "Adding notification request"'
    ' AND composedMessage CONTAINS "destinations"'
)

DEFAULTS = {
    "sound": DEFAULT_SOUND,
    "cooldown": DEFAULT_COOLDOWN,
    "poll": DEFAULT_POLL,
    "enabled": True,
}


def load_config():
    """Load config from file, falling back to defaults for missing keys."""
    config = dict(DEFAULTS)
    try:
        with open(CONFIG_PATH, "r") as f:
            user = json.load(f)
            config.update(user)
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return config


def save_default_config():
    """Create the config file with defaults if it doesn't exist."""
    if os.path.exists(CONFIG_PATH):
        return
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(DEFAULTS, f, indent=2)
    print(f"Created config file: {CONFIG_PATH}")


def parse_args():
    p = argparse.ArgumentParser(
        description="Custom notification sound for WhatsApp Desktop on macOS."
    )
    p.add_argument("--list-sounds", action="store_true",
                   help="List available macOS system sounds and exit")
    p.add_argument("--config", action="store_true",
                   help="Print current config and exit")
    return p.parse_args()


def list_sounds():
    sounds_dir = "/System/Library/Sounds"
    if not os.path.isdir(sounds_dir):
        print("Could not find system sounds directory.")
        return
    sounds = sorted(f for f in os.listdir(sounds_dir) if f.endswith(".aiff"))
    print("Available macOS system sounds:\n")
    for s in sounds:
        name = s.replace(".aiff", "")
        print(f"  {name:15s} → /System/Library/Sounds/{s}")
    print(f"\nSet in {CONFIG_PATH}:")
    print(f'  "sound": "/System/Library/Sounds/Glass.aiff"')


def show_config():
    config = load_config()
    print(f"Config file: {CONFIG_PATH}\n")
    print(json.dumps(config, indent=2))
    print(f"\nEdit with: nano {CONFIG_PATH}")
    print("Changes take effect within a few seconds — no restart needed.")


def play(sound_path):
    subprocess.Popen(
        ["/usr/bin/afplay", sound_path],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main():
    args = parse_args()

    if args.list_sounds:
        list_sounds()
        sys.exit(0)

    if args.config:
        show_config()
        sys.exit(0)

    save_default_config()
    config = load_config()
    print(f"WhatsApp Purr running — sound: {config['sound']}, "
          f"cooldown: {config['cooldown']}s, poll: {config['poll']}s")
    print(f"Config: {CONFIG_PATH} (edit anytime, changes apply live)")

    seen_ids = set()
    last_play = 0

    while True:
        # Reload config every cycle so edits take effect live
        config = load_config()

        if not config.get("enabled", True):
            time.sleep(config.get("poll", DEFAULT_POLL))
            continue

        try:
            poll = config.get("poll", DEFAULT_POLL)
            result = subprocess.run(
                ["/usr/bin/log", "show", "--last", f"{int(poll) + 1}s",
                 "--predicate", PREDICATE, "--style", "compact"],
                capture_output=True, text=True, timeout=10,
            )
            ids = re.findall(
                r"Adding notification request (\S+) to destinations", result.stdout
            )
            new_ids = [i for i in ids if i not in seen_ids]
            if new_ids:
                seen_ids.update(new_ids)
                now = time.time()
                cooldown = config.get("cooldown", DEFAULT_COOLDOWN)
                if now - last_play >= cooldown:
                    sound = config.get("sound", DEFAULT_SOUND)
                    if os.path.isfile(sound):
                        play(sound)
                    last_play = now
                # Prevent unbounded memory growth
                if len(seen_ids) > 1000:
                    seen_ids.clear()
        except subprocess.TimeoutExpired:
            pass
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
        time.sleep(config.get("poll", DEFAULT_POLL))


if __name__ == "__main__":
    main()
