#!/usr/bin/env python3
"""
WhatsApp Purr — Custom notification sounds for WhatsApp Desktop on macOS.
https://github.com/hendrilmuinarczyki/whatsapp-purr
"""
import argparse, subprocess, re, time, sys, os

DEFAULT_SOUND = "/System/Library/Sounds/Purr.aiff"
DEFAULT_COOLDOWN = 0
DEFAULT_POLL = 2

PREDICATE = (
    'process == "WhatsApp"'
    ' AND composedMessage CONTAINS "Adding notification request"'
    ' AND composedMessage CONTAINS "destinations"'
)


def parse_args():
    p = argparse.ArgumentParser(description="Custom notification sound for WhatsApp Desktop on macOS.")
    p.add_argument("--sound", default=DEFAULT_SOUND, help=f"Path to .aiff/.mp3/.wav sound file (default: {DEFAULT_SOUND})")
    p.add_argument("--cooldown", type=float, default=DEFAULT_COOLDOWN, help=f"Min seconds between sounds (default: {DEFAULT_COOLDOWN})")
    p.add_argument("--poll", type=float, default=DEFAULT_POLL, help=f"Polling interval in seconds (default: {DEFAULT_POLL})")
    p.add_argument("--list-sounds", action="store_true", help="List available macOS system sounds and exit")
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
    print(f"\nUsage: whatsapp-purr --sound /System/Library/Sounds/Glass.aiff")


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

    if not os.path.isfile(args.sound):
        print(f"Error: sound file not found: {args.sound}", file=sys.stderr)
        sys.exit(1)

    print(f"WhatsApp Purr running — sound: {args.sound}, cooldown: {args.cooldown}s, poll: {args.poll}s")

    seen_ids = set()
    last_play = 0

    while True:
        try:
            result = subprocess.run(
                ["/usr/bin/log", "show", "--last", f"{int(args.poll) + 1}s",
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
                if now - last_play >= args.cooldown:
                    play(args.sound)
                    last_play = now
                # Prevent unbounded memory growth
                if len(seen_ids) > 1000:
                    seen_ids.clear()
        except subprocess.TimeoutExpired:
            pass
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
        time.sleep(args.poll)


if __name__ == "__main__":
    main()
