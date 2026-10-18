"""Build requests and read replies for each API style a Foundry deployment can use."""
from foundry_client.config import ANTHROPIC_VERSION

ANTHROPIC = "anthropic"
OPENAI = "openai"
API_STYLES = (ANTHROPIC, OPENAI)


def _openai_base(endpoint):
    """Return the OpenAI-compatible base URL, adding /openai/v1 if it is missing."""
    if "/openai" in endpoint:
        return endpoint
    return f"{endpoint}/openai/v1"


def build_request(api, endpoint, deployment, key, messages, max_tokens, system="", temperature=None):
    """Return (url, headers, body) for a conversation in the given API style.

    messages is the list of {"role", "content"} turns so far; system is an
    optional system prompt; temperature, when not None, is sent as given.
    """
    if api == OPENAI:
        url = f"{_openai_base(endpoint)}/chat/completions"
        headers = {"api-key": key, "content-type": "application/json"}
        # Newer OpenAI models reject max_tokens and expect max_completion_tokens.
        if system:
            messages = [{"role": "system", "content": system}] + messages
        body = {
            "model": deployment,  # on Foundry this is the deployment name
            "max_completion_tokens": max_tokens,
            "messages": messages,
        }
        if temperature is not None:
            body["temperature"] = temperature
        return url, headers, body

    url = f"{endpoint}/anthropic/v1/messages"
    headers = {
        "x-api-key": key,
        "anthropic-version": ANTHROPIC_VERSION,
        "content-type": "application/json",
    }
    body = {"model": deployment, "max_tokens": max_tokens, "messages": messages}
    if system:
        body["system"] = system
    if temperature is not None:
        body["temperature"] = temperature
    return url, headers, body


def parse_response(api, data):
    """Return (reply text, usage dict) from a response body in the given API style."""
    usage = data.get("usage") or {}

    if api == OPENAI:
        choices = data.get("choices") or [{}]
        reply = (choices[0].get("message") or {}).get("content") or ""
        return reply, {
            "input_tokens": usage.get("prompt_tokens"),
            "output_tokens": usage.get("completion_tokens"),
        }

    # The reply is a list of content blocks; keep only the text ones.
    reply = "".join(b["text"] for b in data["content"] if b["type"] == "text")
    return reply, {
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
    }
