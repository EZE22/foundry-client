from foundry_client.storage import load_replies, save_reply

USAGE = {"input_tokens": 10, "output_tokens": 20}


def test_save_reply_appends_records(tmp_path):
    path = tmp_path / "data" / "replies.json"

    save_reply("q1", "a1", "dep", "fable", USAGE, elapsed_seconds=1.25, path=path)
    save_reply("q2", "a2", "dep", "fable", USAGE, path=path)

    records = load_replies(path=path)
    assert [(r["question"], r["reply"]) for r in records] == [("q1", "a1"), ("q2", "a2")]
    assert records[0]["deployment"] == "dep"
    assert records[0]["profile"] == "fable"
    assert records[0]["usage"] == USAGE
    assert records[0]["elapsed_seconds"] == 1.25
    assert records[1]["elapsed_seconds"] is None
    assert "timestamp" in records[0]


def test_load_replies_with_no_file_returns_empty(tmp_path):
    assert load_replies(path=tmp_path / "missing.json") == []
