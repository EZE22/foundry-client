from foundry_client import config


def test_load_config_reads_and_cleans_values(monkeypatch):
    # Stop load_dotenv from pulling in the real .env.
    monkeypatch.setattr(config, "load_dotenv", lambda: None)
    monkeypatch.setenv("AZURE_AI_ENDPOINT", " https://example.test/ ")
    monkeypatch.setenv("AZURE_AI_DEPLOYMENT", "dep")
    monkeypatch.setenv("AZURE_AI_KEY_2", "bbb")
    monkeypatch.setenv("AZURE_AI_KEY_1", "aaa")
    monkeypatch.setenv("AZURE_AI_KEY_3", "   ")

    endpoint, deployment, keys = config.load_config()

    assert endpoint == "https://example.test"
    assert deployment == "dep"
    assert keys == [("AZURE_AI_KEY_1", "aaa"), ("AZURE_AI_KEY_2", "bbb")]
