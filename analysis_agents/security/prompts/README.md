# Security Agent Prompts

This folder contains prompts for use with GitHub Copilot to perform security analysis.

## Available Prompts

### `security-analysis.md`
Comprehensive security analysis prompt covering:
- Hardcoded secrets detection
- Insecure function usage
- SQL and command injection vulnerabilities
- OWASP Top 10 checks

**Usage:** Use with code blocks or context agent output for comprehensive security review.

### `secret-detection.md`
Specialized prompt for detecting hardcoded secrets:
- API keys
- Tokens
- Passwords
- Private keys

**Usage:** Focused analysis on credential and secret management issues.

## Integration

These prompts can be used with:
- `gh copilot chat` command
- GitHub Copilot in VS Code
- Direct integration with security agent CLI (future enhancement)

## Example Usage

```bash
# Using with gh copilot chat
gh copilot chat --prompt "$(cat prompts/security-analysis.md)"

# Or with context from context agent
gh copilot chat --prompt "$(cat prompts/security-analysis.md)" --context context_snapshot.md
```

