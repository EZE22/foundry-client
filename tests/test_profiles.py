from foundry_client import config


def test_load_profiles_reads_each_env_file(tmp_path, monkeypatch):
    # No default settings from the real .env or the environment.
    monkeypatch.setattr(config, "load_config", lambda: ("", "", []))
    (tmp_path / "sonnet.env").write_text(
        "AZURE_AI_ENDPOINT=https://a.test/\nAZURE_AI_DEPLOYMENT=sonnet\nAZURE_AI_KEY=k1\nAZURE_AI_SYSTEM=Be brief.\n"
    )
    (tmp_path / "other.env").write_text(
        "AZURE_AI_ENDPOINT=https://b.test\nAZURE_AI_DEPLOYMENT=other\n"
    )
    (tmp_path / "example.env").write_text("AZURE_AI_ENDPOINT=https://example\n")

    profiles = config.load_profiles(profiles_dir=tmp_path)

    assert sorted(profiles) == ["other", "sonnet"]  # example.env is skipped
    assert profiles["sonnet"].endpoint == "https://a.test"
    assert profiles["sonnet"].keys == [("AZURE_AI_KEY", "k1")]
    assert profiles["sonnet"].problem == ""
    assert profiles["sonnet"].system == "Be brief."
    assert profiles["other"].problem == "no AZURE_AI_KEY* value found"


def test_default_profile_comes_from_dotenv_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "load_config", lambda: ("https://x.test", "dep", [("AZURE_AI_KEY_1", "k")]))

    profiles = config.load_profiles(profiles_dir=tmp_path / "missing")

    assert list(profiles) == ["default"]
    assert profiles["default"].deployment == "dep"
