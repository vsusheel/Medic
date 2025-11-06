# Secret Detection Prompt

Specialized prompt for detecting hardcoded secrets in code.

## Prompt

```
You are a security expert specializing in secret detection. Scan the following code for hardcoded secrets:

{code_block}

Look for:
- API keys (OpenAI, AWS, Google, etc.)
- GitHub Personal Access Tokens
- Database passwords
- OAuth tokens and refresh tokens
- Private keys (RSA, EC, etc.)
- Slack tokens
- JWT secrets
- Any pattern that looks like a credential

For each secret found:
1. Identify the type of secret
2. Note the line number
3. Provide a recommendation for secure storage
4. Suggest tools for secret management (environment variables, secrets managers, etc.)

Output format:
- Secret Type: [type]
- Location: [file:line]
- Recommendation: [how to fix]
```

