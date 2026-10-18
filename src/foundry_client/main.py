"""Check whether the Azure AI Foundry API key(s) in .env and profiles/ work."""
from foundry_client.checker import check_key
from foundry_client.config import load_profiles
from foundry_client.masking import mask_key
from foundry_client.report import print_result


def main():
    profiles = load_profiles()
    if not profiles:
        print("No settings found. Fill in .env or add a file to profiles/")
        return

    for profile in profiles.values():
        # Skip a profile whose basics are missing, but keep checking the rest.
        if profile.problem:
            print(f"{profile.name}: skipped, {profile.problem}\n")
            continue

        # Test each key with one minimal call and print the outcome.
        for name, key in profile.keys:
            passed, reason = check_key(profile.endpoint, profile.deployment, key, profile.api)
            print_result(
                f"{profile.name} / {name}", mask_key(key),
                profile.endpoint, profile.deployment, passed, reason,
            )
