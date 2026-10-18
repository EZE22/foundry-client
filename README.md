# foundry-client

Checks that your Azure AI Foundry API keys work, and lets you ask Claude Fable a question from the terminal.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Then fill in `.env`:

- `AZURE_AI_ENDPOINT`: your Foundry resource URL
- `AZURE_AI_DEPLOYMENT`: the deployment name (for example `claude-fable-5-1`)
- `AZURE_AI_KEY_1`, `AZURE_AI_KEY_2`, ...: one variable per key to test

## Usage

```bash
foundry-check   # test every AZURE_AI_KEY_* with one minimal call
foundry-ask     # type a question and print Fable's reply
```

`python -m foundry_client` also runs the key check.

## Tests

```bash
pytest
```

## Layout

```
src/foundry_client/   the package (config, checker, masking, report, ask, main)
tests/                pytest tests
pyproject.toml        project metadata, dependencies, console commands
requirements.txt      pinned versions for a plain pip install
.env.example          template for your local .env
```
