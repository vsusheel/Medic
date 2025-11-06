# Security Analysis Prompt

Use this prompt with GitHub Copilot to perform security analysis on Python code.

## Prompt

```
You are a security analysis expert. Analyze the following Python code for security vulnerabilities.

Focus on:
1. Hardcoded secrets (API keys, passwords, tokens)
2. Insecure function usage (eval, exec, pickle.loads, etc.)
3. SQL injection vulnerabilities
4. Command injection vulnerabilities (shell=True in subprocess)
5. Insecure cryptographic practices
6. Missing input validation
7. OWASP Top 10 vulnerabilities

Code to analyze:
{code_block}

Provide:
- List of security issues found
- Severity level for each issue (critical, high, medium, low)
- Specific line numbers where issues occur
- Recommendations for fixing each issue
- References to security best practices
```

## Usage with Context Agent Output (SBOM)

When used with context agent output, include the SBOM information for comprehensive dependency analysis:

```
You are a security analysis expert. Analyze the following Python repository for security vulnerabilities.

Repository Context (SBOM):
{context_snapshot}

SBOM Components:
{components_table}

Dependencies:
{dependencies_list}

Code to analyze:
{code_block}

Focus on:
1. Dependency vulnerabilities from the SBOM components
2. Unpinned or unspecified versions in dependencies
3. Hardcoded secrets in code
4. Insecure patterns
5. Security best practices violations
6. OWASP Top 10 vulnerabilities

Provide a comprehensive security analysis report that includes:
- Dependency security assessment from SBOM
- Code-level security issues
- Prioritized recommendations
```

