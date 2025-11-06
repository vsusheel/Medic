# Context Agent

Generate a Markdown snapshot of a Python repository so you can feed a concise, integrity-protected view of the codebase into GitHub Copilot or other assistants.

## Features

- Traverses a repository and captures every Python module.
- Splits code into hashed chunks while embedding the raw source in fenced blocks.
- Summarises imports, functions, and classes for quick navigation.
- Produces a manifest with per-file and per-chunk SHA256 digests to help verify integrity.
- Optionally asks GitHub Copilot (via the `gh` CLI) for a high-level project summary, embedding the response alongside the manifest.

## Installation

```bash
pip install .
```

## Usage

```bash
context-agent /path/to/repository -o context_snapshot.md
```

Key options:

- `--chunk-size N` – override the maximum characters per code chunk (default `2000`).
- `--max-file-size N` – skip files larger than `N` bytes (default `200000`).
- `--no-code` – omit code blocks and only export metadata and summaries.
- `--copilot-summary` – request a high-level summary from GitHub Copilot and embed it at the top of the Markdown file.
- `--copilot-model NAME` – choose the Copilot model (default `gpt-4o-mini`).
- `--copilot-extra TEXT` – append extra instructions to the Copilot prompt.
- `--copilot-top-files N` – limit how many large files are described in the Copilot prompt (default `6`).

### Using GitHub Copilot

1. Install the GitHub CLI (`gh`) and authenticate with a Personal Access Token (PAT) that has access to GitHub Copilot:

   ```bash
   echo "$GITHUB_TOKEN" | gh auth login --hostname github.com --with-token
   ```

2. Run the agent with `--copilot-summary` to embed the generated overview:

   ```bash
   context-agent . -o context_snapshot.md --copilot-summary
   ```

The prompt sent to Copilot is included (within a collapsible section) so you can review exactly what project metadata left your machine.

The CLI writes a Markdown file containing:

1. Repository overview and dependency inventory.
2. An integrity manifest with SHA256 hashes and chunk counts per file.
3. Detailed sections per Python file, including module summaries and code chunks with individual hashes.

## Verifying Integrity

The manifest hash is calculated from the ordered list of file hashes. To verify:

1. Re-run `context-agent` with the same options.
2. Compare the manifest hash in the new Markdown file with the original.
3. For deeper verification, recompute the SHA256 hash of any file or chunk and compare it with the recorded value.

## Development

```bash
python -m context_agent.cli --help
```

The package requires Python 3.10 or newer. For Python versions prior to 3.11, `tomli` is installed automatically to parse `pyproject.toml` files.

## Outbound Network Considerations

- Running `context-agent` without `--copilot-summary` is fully local; no data leaves your machine.
- When `--copilot-summary` is supplied, the tool shells out to `gh copilot chat`, which sends the generated prompt (repository name, statistics, dependency list, and summaries of the largest files) to GitHub’s Copilot service over HTTPS. No raw code chunks are transmitted—only metadata and docstrings captured in the prompt.
- Authentication is handled by `gh` using your PAT; ensure it is scoped appropriately and stored securely (for example, via the GitHub CLI keychain).
- Responses from Copilot are cached locally in the output Markdown file so you can review them offline and audit the prompt that was sent.
