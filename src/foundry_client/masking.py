"""Key masking so a full key is never printed."""


def mask_key(key):
    """Return the key as ****abcd (only the last four characters shown)."""
    return "****" + key[-4:]
