#!/usr/bin/env python3
"""Starts the real client without a screen (Xvfb, software OpenGL), waits for the title screen, takes a screenshot, stops it and
greps the log. For cloud sessions; also works on any Linux machine with Xvfb. Standard library only.

Usage (repo root):  python3 tools/check_client.py [--sable] [--timeout SECONDS] [--shot PATH] [--no-warn] [--grep REGEX [-m N] [-C N]]

What it adds to check_boot.py (a server): client setup, renderer and client mixins, every blockstate, model, texture atlas and
shader. About 1-2 minutes. Needs a finished build first in a new clone (`python3 tools/build_quiet.py`).
    --sable       adds -Pwith_sable=true
    --timeout     give up after this many seconds (default 400)
    --shot PATH   where the screenshot goes (default build/client.png)
    --grep REGEX  print matching log lines afterwards (as in check_log.py)

Errors:
  client-fail     the client crashed or exited before its resources were loaded
  client-timeout  the resources were not loaded in time (stopped)
  client-setup    no Xvfb, or it did not start
Plus every log-* finding of check_log.py.

Not seen: anything inside a world (placed blocks, block entity renderers, Flywheel visuals, contraptions, GUIs, JEI, Ponder). A pass
means "the client loads and every model resolves", not "it looks right": those visuals stay "not seen in game".
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

from _check_common import ROOT, cli, rel

NAME = "check_client"
PREFIXES = ("client-", "log-")  # finding ids this check emits (stale-allowlist detection)
LOADED = "textures/atlas/gui.png-atlas"  # the last atlas: every model and texture has been read
QUIET = 12  # seconds without a new log line after LOADED: the reload is over and the title screen is up


def _arg(argv, flag, default):
    return argv[argv.index(flag) + 1] if flag in argv else default


def _start_xvfb():
    """(process, ":N") of a new virtual screen; Xvfb picks a free number itself."""
    proc = subprocess.Popen(["Xvfb", "-displayfd", "1", "-screen", "0", "1280x720x24", "-nolisten", "tcp"],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    number = proc.stdout.readline().strip()
    return proc, (":" + number if number else None)


def _stop(proc, seconds=20):
    """End a process group we started: politely first, so that Gradle takes the game down with it."""
    for sig in (signal.SIGINT, signal.SIGKILL):
        if proc.poll() is not None:
            return
        try:
            os.killpg(proc.pid, sig)
            proc.wait(timeout=seconds)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            pass


def run(ctx):
    argv = sys.argv[1:]
    timeout = int(_arg(argv, "--timeout", 400))
    shot = Path(_arg(argv, "--shot", ROOT / "build" / "client.png"))
    if not shutil.which("Xvfb"):
        ctx.error("client-setup", "Xvfb is not installed (Linux only: apt-get install xvfb; on a Mac use ./gradlew runClient)")
        return
    screen, display = _start_xvfb()
    if not display:
        ctx.error("client-setup", "Xvfb did not start")
        return
    # --no-daemon: the game is then below our own process group, and stopping it cannot touch another build's daemon.
    cmd = [str(ROOT / "gradlew"), "runClient", "--console=plain", "--no-daemon"] + (["-Pwith_sable=true"] if "--sable" in argv else [])
    print("running: %s on display %s (timeout %ds)" % (" ".join(cmd[1:]), display, timeout))
    started = time.time()
    proc = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            errors="replace", start_new_session=True, env=dict(os.environ, DISPLAY=display, LIBGL_ALWAYS_SOFTWARE="1"))
    lines, last, loaded = [], [started], threading.Event()

    def pump():
        for line in proc.stdout:
            lines.append(line.rstrip("\n"))
            last[0] = time.time()
            if LOADED in line:
                loaded.set()

    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    ready = False
    try:
        while proc.poll() is None and time.time() - started < timeout:
            if loaded.is_set() and time.time() - last[0] > QUIET:
                ready = True
                break
            time.sleep(0.5)
        exit_code = proc.poll()
        if ready and shutil.which("import"):
            shot.parent.mkdir(parents=True, exist_ok=True)
            took = subprocess.run(["import", "-display", display, "-window", "root", str(shot)], capture_output=True, timeout=30)
            print("screenshot: %s" % (rel(shot) if took.returncode == 0 else "failed"))
    finally:
        _stop(proc)
        screen.terminate()
        screen.wait(timeout=10)
    reader.join(timeout=10)

    if ready:
        print("client loaded its resources in %.0fs and was stopped" % (time.time() - started))
    elif exit_code is not None:
        tail = [l for l in lines if re.search(r"error|exception|crash|what went wrong", l, re.I)][-4:] or lines[-4:]
        ctx.error("client-fail", "the client exited early (%s): %s" % (exit_code, " | ".join(tail)[:600]))
    else:
        ctx.error("client-timeout", "not loaded after %ds; last lines: %s" % (timeout, " | ".join(lines[-3:])[:400]))
    import check_log
    check_log.run(ctx)


if __name__ == "__main__":
    code = cli(NAME, run)
    if "--grep" in sys.argv:
        import check_log
        check_log.grep_log()
    sys.exit(code)
