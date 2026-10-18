"""Persist questions and replies to a pretty-printed JSON file (a list of records)."""
import json
from datetime import datetime, timezone
from pathlib import Path

# <project root>/data/replies.json
REPLIES_FILE = Path(__file__).resolve().parents[2] / "data" / "replies.json"


def load_replies(path=REPLIES_FILE):
    """Return every saved record as a list of dicts (empty if no file yet)."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def save_reply(question, reply, deployment, profile, usage, elapsed_seconds=None,
               path=REPLIES_FILE):
    """Add one question/reply record to the file, creating it if needed.

    elapsed_seconds is how long the model took to respond (None if not measured).
    """
    records = load_replies(path)
    records.append({
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "profile": profile,
        "deployment": deployment,
        "question": question,
        "reply": reply,
        "usage": usage,
        "elapsed_seconds": elapsed_seconds,
    })

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=2, ensure_ascii=False)
        file.write("\n")
