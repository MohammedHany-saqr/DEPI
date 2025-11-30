import os
import tempfile

from utils import save_chat_history, load_history


def test_save_and_load_history(tmp_path):
    path = tmp_path / "hist.jsonl"
    # No file initially
    assert not path.exists()

    save_chat_history("hello", "hi there", cached=False, filename=str(path))
    save_chat_history("hello2", "hi again", cached=True, filename=str(path))

    assert path.exists()
    items = load_history(filename=str(path))
    assert isinstance(items, list)
    assert len(items) == 2
    assert items[0]["user"] == "hello"
    assert items[1]["cached"] is True
