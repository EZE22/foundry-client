from foundry_client.api import build_request, parse_response

MSGS = [{"role": "user", "content": "hi"}]


def test_anthropic_request_uses_messages_path_and_x_api_key():
    url, headers, body = build_request("anthropic", "https://r.test", "dep", "k", MSGS, 50)

    assert url == "https://r.test/anthropic/v1/messages"
    assert headers["x-api-key"] == "k"
    assert body == {"model": "dep", "max_tokens": 50, "messages": MSGS}


def test_openai_request_uses_chat_completions_and_api_key_header():
    url, headers, body = build_request("openai", "https://r.test/openai/v1", "dep", "k", MSGS, 50)

    assert url == "https://r.test/openai/v1/chat/completions"
    assert headers["api-key"] == "k"
    assert body["max_completion_tokens"] == 50
    assert "max_tokens" not in body


def test_openai_request_adds_openai_path_when_missing():
    url, _, _ = build_request("openai", "https://r.test", "dep", "k", MSGS, 50)

    assert url == "https://r.test/openai/v1/chat/completions"


def test_parse_anthropic_response():
    data = {
        "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": "Hi!"}],
        "usage": {"input_tokens": 3, "output_tokens": 4},
    }

    assert parse_response("anthropic", data) == ("Hi!", {"input_tokens": 3, "output_tokens": 4})


def test_parse_openai_response():
    data = {
        "choices": [{"message": {"content": "Hello"}}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 6},
    }

    assert parse_response("openai", data) == ("Hello", {"input_tokens": 5, "output_tokens": 6})


def test_parse_openai_response_with_no_content_gives_empty_reply():
    data = {"choices": [{"message": {"content": None}}], "usage": {}}

    reply, _ = parse_response("openai", data)

    assert reply == ""


def test_anthropic_system_prompt_is_a_top_level_field():
    _, _, body = build_request("anthropic", "https://r.test", "dep", "k", MSGS, 50, "Be brief.")

    assert body["system"] == "Be brief."
    assert body["messages"] == MSGS


def test_openai_system_prompt_is_the_first_message():
    _, _, body = build_request("openai", "https://r.test", "dep", "k", MSGS, 50, "Be brief.")

    assert body["messages"][0] == {"role": "system", "content": "Be brief."}
    assert body["messages"][1:] == MSGS
    assert MSGS[0]["role"] == "user"  # the caller's list is not modified


def test_history_is_sent_in_full():
    history = [
        {"role": "user", "content": "my name is Sam"},
        {"role": "assistant", "content": "Hi Sam"},
        {"role": "user", "content": "what is my name?"},
    ]

    _, _, body = build_request("anthropic", "https://r.test", "dep", "k", history, 50)

    assert body["messages"] == history


def test_default_body_is_unchanged_for_both_styles():
    _, _, anthropic_body = build_request("anthropic", "https://r.test", "dep", "k", MSGS, 50)
    _, _, openai_body = build_request("openai", "https://r.test", "dep", "k", MSGS, 50)

    assert anthropic_body == {"model": "dep", "max_tokens": 50, "messages": MSGS}
    assert openai_body == {"model": "dep", "max_completion_tokens": 50, "messages": MSGS}


def test_temperature_none_adds_no_key():
    for api in ("anthropic", "openai"):
        _, _, body = build_request(api, "https://r.test", "dep", "k", MSGS, 50, temperature=None)

        assert "temperature" not in body


def test_temperature_is_a_top_level_key_for_both_styles():
    for api in ("anthropic", "openai"):
        _, _, body = build_request(api, "https://r.test", "dep", "k", MSGS, 50, temperature=0.3)

        assert body["temperature"] == 0.3


def test_temperature_zero_is_sent_and_not_validated():
    for api in ("anthropic", "openai"):
        _, _, zero = build_request(api, "https://r.test", "dep", "k", MSGS, 50, temperature=0)
        _, _, high = build_request(api, "https://r.test", "dep", "k", MSGS, 50, temperature=5)

        assert zero["temperature"] == 0
        assert high["temperature"] == 5
