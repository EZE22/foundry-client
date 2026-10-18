"""Load settings from .env and from the profiles/ folder using python-dotenv."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values, load_dotenv

# Anthropic Messages API version expected by Claude on Foundry.
ANTHROPIC_VERSION = "2023-06-01"

# <project root>/profiles: one <name>.env file per model or key to test.
PROFILES_DIR = Path(__file__).resolve().parents[2] / "profiles"
DEFAULT_PROFILE = "default"
EXAMPLE_PROFILE_FILE = "example.env"


@dataclass
class Profile:
    """One endpoint + deployment + set of keys that can be tested or asked."""

    name: str
    endpoint: str
    deployment: str
    keys: list  # list of (variable_name, value)
    api: str = "anthropic"  # "anthropic" or "openai"
    system: str = ""  # optional system prompt sent with every request

    @property
    def problem(self):
        """Return what is missing from this profile, or "" if it is complete."""
        if not self.endpoint or not self.deployment:
            return "AZURE_AI_ENDPOINT and AZURE_AI_DEPLOYMENT must be set"
        if not self.keys:
            return "no AZURE_AI_KEY* value found"
        if self.api not in ("anthropic", "openai"):
            return f"AZURE_AI_API must be 'anthropic' or 'openai', not '{self.api}'"
        return ""


def load_config():
    """Return (endpoint, deployment, keys).

    keys is a list of (variable_name, value) for every AZURE_AI_KEY_* variable
    that has a non-empty value, sorted by name.
    """
    # Reads .env into os.environ; the file contents are never printed.
    load_dotenv()

    endpoint = os.getenv("AZURE_AI_ENDPOINT", "").strip().rstrip("/")
    deployment = os.getenv("AZURE_AI_DEPLOYMENT", "").strip()

    # Collect every variable named AZURE_AI_KEY_<something>.
    keys = [
        (name, value.strip())
        for name, value in sorted(os.environ.items())
        if name.startswith("AZURE_AI_KEY_") and value.strip()
    ]
    return endpoint, deployment, keys


def _clean_keys(values):
    """Return sorted (name, value) pairs for non-empty AZURE_AI_KEY* entries."""
    return [
        (name, value.strip())
        for name, value in sorted(values.items())
        if name.startswith("AZURE_AI_KEY") and value and value.strip()
    ]


def load_profiles(profiles_dir=PROFILES_DIR):
    """Return {name: Profile}: the .env settings as "default", then profiles/*.env.

    A profiles/<name>.env file is read without touching os.environ, so profiles
    never leak into each other. A file called default.env replaces the .env one.
    """
    profiles = {}

    endpoint, deployment, keys = load_config()
    if endpoint or deployment or keys:
        api = os.getenv("AZURE_AI_API", "anthropic").strip().lower()
        system = os.getenv("AZURE_AI_SYSTEM", "").strip()
        profiles[DEFAULT_PROFILE] = Profile(
            DEFAULT_PROFILE, endpoint, deployment, keys, api, system
        )

    if profiles_dir.is_dir():
        for path in sorted(profiles_dir.glob("*.env")):
            if path.name == EXAMPLE_PROFILE_FILE:
                continue
            values = dotenv_values(path)
            profiles[path.stem] = Profile(
                name=path.stem,
                endpoint=(values.get("AZURE_AI_ENDPOINT") or "").strip().rstrip("/"),
                deployment=(values.get("AZURE_AI_DEPLOYMENT") or "").strip(),
                keys=_clean_keys(values),
                api=(values.get("AZURE_AI_API") or "anthropic").strip().lower(),
                system=(values.get("AZURE_AI_SYSTEM") or "").strip(),
            )
    return profiles
