#!/usr/bin/env python3
"""PostToolBatch hook: remind a long chat to batch after several lone tool calls in a row.

Chats batch well in their first ~10 requests and then almost stop, just when the context (and so the price of each request) is
largest. PostToolBatch fires once per model request with the list of its tool calls, so this counts requests and the current run of
one-call requests per session, and adds a short reminder to the context when the run reaches STREAK after request FROM_REQUEST.
It never blocks. Subagents are skipped: their brief already carries the batching block (batch_guard.py rule 5).
CLAUDE_BATCH_NUDGE=off keeps counting but stays silent. Counts live in <tmp>/claude-batch-nudge/<session>.json. Standard library only.
"""
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

FROM_REQUEST = 20
STREAK = 4
KEEP_DAYS = 7
NOT_WORK = {"AskUserQuestion", "Agent", "Skill", "ToolSearch", "ExitPlanMode", "Monitor"}  # cannot sensibly be batched

TEXT = ("BATCH CHECK: your last {streak} requests each made ONE tool call (request {n} of this chat). Every request re-sends the whole "
        "context. Before the next message, list the next 2-3 steps and send every call that does not need another's output in that ONE "
        "message: all Writes and Edits of the feature together, all Reads together, and the build and checks chained in the same message "
        "after the edits. After a failure, fix every error at once, then rebuild once. Send a lone call only if you can name the output "
        "the next call needs from it.")


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    calls = [c for c in data.get("tool_calls") or [] if c.get("tool_name") not in NOT_WORK]
    if data.get("agent_id") or not calls:
        return
    folder = Path(tempfile.gettempdir()) / "claude-batch-nudge"
    folder.mkdir(exist_ok=True)
    state_file = folder / (re.sub(r"[^\w-]", "_", str(data.get("session_id") or "none")) + ".json")
    try:
        state = json.loads(state_file.read_text())
    except (OSError, ValueError):
        state = {"requests": 0, "streak": 0, "nudges": []}
        for old in folder.glob("*.json"):
            if time.time() - old.stat().st_mtime > KEEP_DAYS * 86400:
                old.unlink(missing_ok=True)
    state["requests"] += 1
    state["streak"] = state["streak"] + 1 if len(calls) == 1 else 0
    if state["streak"] >= STREAK and state["requests"] >= FROM_REQUEST:
        state["nudges"].append(state["requests"])
        if os.environ.get("CLAUDE_BATCH_NUDGE") != "off":
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PostToolBatch",
                "additionalContext": TEXT.format(streak=state["streak"], n=state["requests"])}}))
        state["streak"] = 0
    state_file.write_text(json.dumps(state))


if __name__ == "__main__":
    main()
