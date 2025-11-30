import os
import json
from datetime import datetime
from typing import Optional

# ملف حفظ السجل
HISTORY_FILE = "chat_history.jsonl"

def save_chat_history(user: str, bot: str, cached: bool = False, filename: str = HISTORY_FILE):
    """Append a JSON line with timestamp, user input and bot response."""
    entry = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "user": user,
        "bot": bot,
        "cached": cached,
    }
    try:
        with open(filename, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"Error saving history: {e}")

def load_history(filename: str = HISTORY_FILE, limit: Optional[int] = 200):
    """Load recent history entries from file (last `limit` lines)."""
    if not os.path.exists(filename):
        return []
    
    lines = []
    try:
        with open(filename, "r", encoding="utf-8") as fh:
            for l in fh:
                try:
                    lines.append(json.loads(l))
                except json.JSONDecodeError:
                    continue # تجاهل الأسطر التالفة إن وجدت
    except Exception as e:
        print(f"Error loading history: {e}")
        return []
        
    return lines[-limit:]

def clear_history(filename: str = HISTORY_FILE):
    """Delete the history file to clear conversations."""
    if os.path.exists(filename):
        try:
            os.remove(filename)
        except Exception as e:
            print(f"Error clearing history: {e}")