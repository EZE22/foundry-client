"""Ask the user a question, send it to Fable on Foundry, and print the reply."""
import argparse
import time

import requests

from foundry_client.api import ANTHROPIC, build_request, parse_response
from foundry_client.config import load_profiles
from foundry_client.storage import save_reply

# Fable thinks before answering, so allow longer than the key check's 15s.
TIMEOUT_SECONDS = 300
MAX_TOKENS = 16000

def ask_fable(endpoint, deployment, key, messages, api=ANTHROPIC, system=""):
    """Send the conversation so far and return (reply text, usage dict, seconds taken)."""
    url, headers, body = build_request(
        api, endpoint, deployment, key, messages, MAX_TOKENS, system
    )

    started = time.perf_counter()
    response = requests.post(url, headers=headers, json=body, timeout=TIMEOUT_SECONDS)
    elapsed = time.perf_counter() - started
    response.raise_for_status()
    reply, usage = parse_response(api, response.json())
    return reply, usage, round(elapsed, 2)

def welcome_greeting():
    return"\n***Welcome to the model checker!***\n"

def choose_profile(profiles, name=None, current=None):
    """Return the Profile to use: the named one, the only one, or the user's pick.

    When current is given, pressing Enter (or a bad choice) keeps the current one.
    """
    if name:
        if name not in profiles:
            print(f"No profile called '{name}'. Available: {', '.join(profiles)}")
            return None
        return profiles[name]

    names = list(profiles)
    if len(names) == 1:
        return profiles[names[0]]

    #TODO Welcome Function call
    print("\nAvailable profiles:")
    for number, profile_name in enumerate(names, start=1):
        print(f"  {number}. {profile_name} ({profiles[profile_name].deployment})")
    hint = f", Enter to keep '{current.name}'" if current else ""
    choice = input(f"\nChoose a profile (name or number{hint}): ").strip()
    if not choice and current:
        return current
    if choice.isdigit() and 1 <= int(choice) <= len(names):
        return profiles[names[int(choice) - 1]]
    if choice in profiles:
        return profiles[choice]
    print("Not a valid choice.")
    return current

def prompt_and_ask(profile_name=None):
    """Ask the user for a question on the terminal and print Fable's answer."""
    profiles = load_profiles()
    if not profiles:
        print("No settings found. Fill in .env or add a file to profiles/")
        return

    profile = None
    history = []  # the conversation so far, resent with every question
    while True:
        # The first pass honours --profile; later passes offer the menu again.
        chosen = choose_profile(profiles, profile_name if profile is None else None, profile)
        if chosen is None:
            return
        if chosen.problem:
            print(f"\nProfile '{chosen.name}': {chosen.problem}")
            if profile is None:
                return
        else:
            profile = chosen

        print(f"\nUsing profile '{profile.name}' ({profile.deployment})")
        _, key = profile.keys[0]

        question = input("\nWhat would you like to ask? ").strip()
        if not question:
            print("No question entered.")
            return

        history.append({"role": "user", "content": question})
        try:
            reply, usage, elapsed = ask_fable(
                profile.endpoint, profile.deployment, key, history,
                profile.api, profile.system,
            )
        except requests.RequestException as error:
            print(f"Request failed: {error}")
            history.pop()  # drop the unanswered question
        else:
            print("\n" + (reply or "(the model returned no text)"))
            print(
                f"\n[tokens: {usage['input_tokens']} in, {usage['output_tokens']} out"
                f" | {elapsed:.2f}s]"
            )
            save_reply(
                question, reply, profile.deployment, profile.name, usage,
                elapsed_seconds=elapsed,
            )
            if reply:
                history.append({"role": "assistant", "content": reply})
            else:
                history.pop()  # an empty reply can't be sent back as history

        keep_going = input(
            "\nWould you like to continue (y/n, or 'new' for a fresh conversation)? "
        ).strip().lower()
        if keep_going == "n":
            break
        if keep_going == "new":
            history = []
            print("Started a new conversation.")

def main():
    parser = argparse.ArgumentParser(description="Ask Fable a question.")
    parser.add_argument("-p", "--profile", help="profile to use (default: choose if several)")
    args = parser.parse_args()
    prompt_and_ask(args.profile)

if __name__ == "__main__":
    main()
