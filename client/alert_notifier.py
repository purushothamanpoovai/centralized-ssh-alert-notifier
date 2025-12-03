#!/bin/python3
import sys
import time
import json
from os import path,environ
from fcntl import flock, LOCK_EX, LOCK_SH, LOCK_UN

BIN_FILE = '/tmp/.monitor_alerts.json'
WAIT_INTERVAL = 1


def acquire_lock(f, exclusive=True):
    flock(f.fileno(), LOCK_EX if exclusive else LOCK_SH)


def release_lock(f):
    flock(f.fileno(), LOCK_UN)


# -----------------------------------------------------------
# WRITE ALERT (PROCESS 1)
# -----------------------------------------------------------
def write_alert(tags, title, kv_pairs):
    alert = {
        "tags": tags,
        "title": title,
        "data": dict(kv_pairs)
    }

    # Always open in read/write mode and create if missing
    if not path.exists(BIN_FILE):
        with open(BIN_FILE, "w") as f:
            json.dump([], f)

    with open(BIN_FILE, "r+") as f:
        acquire_lock(f, exclusive=True)
        try:
            # read current list
            try:
                alerts = json.load(f)
            except json.JSONDecodeError:
                alerts = []

            alerts.append(alert)

            # write back cleanly
            f.seek(0)
            f.truncate()
            json.dump(alerts, f)
            f.flush()
        finally:
            release_lock(f)


# -----------------------------------------------------------
# READ + CLEAR (PROCESS 2)
# -----------------------------------------------------------
def read_and_clear_alerts_once():
    if not path.exists(BIN_FILE):
        return []

    with open(BIN_FILE, "r+") as f:
        acquire_lock(f, exclusive=True)
        try:
            try:
                alerts = json.load(f)
            except json.JSONDecodeError:
                alerts = []

            # clear file
            f.seek(0)
            f.truncate()
            json.dump([], f)
            f.flush()

        finally:
            release_lock(f)

    return alerts


# -----------------------------------------------------------
# MONITOR LOOP (PROCESS 2)
# -----------------------------------------------------------
def monitor_alerts():
    while True:
        alerts = read_and_clear_alerts_once()
        if alerts:
            print(json.dumps(alerts), flush=True)
        time.sleep(WAIT_INTERVAL)


# -----------------------------------------------------------
# MAIN
# -----------------------------------------------------------
def main():
    args = sys.argv[1:]


    # reader
    if not args:
        if "SSH_CONNECTION" not in environ:
            print("Reader mode allowed only via SSH.",file=sys.stderr)
        else:
            monitor_alerts()
        return

    # writer
    if len(args) < 2 or (len(args) - 2) % 2 != 0:
        print("Usage: script.py \"<tags>\" \"<title>\" \"key1\" \"value1\" ...")
        return

    tags = args[0]
    title = args[1]
    kv_pairs = zip(args[2::2], args[3::2])
    write_alert(tags, title, kv_pairs)


if __name__ == "__main__":
    main()


