from foundry_client.masking import mask_key


def test_mask_key_shows_only_last_four():
    assert mask_key("sk-secret-abcd") == "****abcd"


def test_mask_key_hides_the_rest():
    assert "secret" not in mask_key("sk-secret-abcd")
