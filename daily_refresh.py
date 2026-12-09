import socket
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
STAMP = BASE / "last_refresh.txt"      # remembers the last successful day
LOG = BASE / "refresh_log.txt"


def already_done_today():
    return STAMP.exists() and STAMP.read_text().strip() == date.today().isoformat()


def wait_for_internet(tries=10, pause=30):
    """After login, Wi-Fi may need a minute to connect."""
    for _ in range(tries):
        try:
            socket.create_connection(("api.adzuna.com", 443), timeout=5).close()
            return True
        except OSError:
            time.sleep(pause)
    return False


def run(script_args):
    with open(LOG, "a", encoding="utf-8") as log:
        log.write(f"\n--- {date.today()} running {' '.join(script_args)} ---\n")
        log.flush()
        result = subprocess.run(
            [sys.executable, *script_args], cwd=BASE,
            stdout=log, stderr=subprocess.STDOUT,
        )
    return result.returncode == 0


def main():
    if already_done_today():
        return
    if not wait_for_internet():
        with open(LOG, "a", encoding="utf-8") as log:
            log.write(f"\n--- {date.today()} no internet, will try again later ---\n")
        return
    if run(["fetch_data.py"]):
        run(["ai_extract.py", "10"])      # up to 10 internships per day
        STAMP.write_text(date.today().isoformat())


if __name__ == "__main__":
    main()