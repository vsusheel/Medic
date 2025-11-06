# Contributing to GitHub Medic

Thank you for your interest in contributing to GitHub Medic! This document provides guidelines and instructions for contributing.

## Project Structure

GitHub Medic is organized as a collection of specialized agents:

```
Medic/
├── context_agent/          # Context and SBOM generation
├── analysis_agents/
│   ├── security/          # Security analysis
│   ├── code_quality/       # Code quality analysis
│   ├── test_coverage/      # Test coverage analysis
│   └── documentation/      # Documentation analysis
├── summary_agent/          # Summary and aggregation
├── README.md
├── CONTRIBUTING.md
└── .gitignore
```

## Contributing Guidelines

### 1. Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Write docstrings for all public functions and classes
- Keep functions focused and single-purpose

### 2. Agent Development

When creating a new agent or enhancing an existing one:

- Follow the pattern established by the context agent
- Use consistent CLI argument patterns
- Generate markdown output by default
- Support integration with GitHub Copilot
- Include comprehensive README documentation

### 3. Testing

- Write tests for new features
- Ensure existing tests pass
- Aim for high test coverage

### 4. Documentation

- Update README.md when adding features
- Document CLI options and usage examples
- Include references to relevant resources

### 5. Integration with GitHub Copilot

All agents should:
- Support `--copilot-summary` or similar flags where appropriate
- Generate prompts compatible with `gh copilot chat`
- Follow patterns from [awesome-copilot](https://github.com/github/awesome-copilot)

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Update documentation
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## Agent-Specific Guidelines

### Context Agent
- Maintain SBOM format compatibility
- Ensure integrity verification works
- Keep dependency parsing accurate

### Analysis Agents
- Follow consistent report formats
- Integrate with context agent output
- Provide actionable recommendations

### Summary Agent
- Aggregate all agent outputs correctly
- Prioritize recommendations appropriately
- Generate clear executive summaries

## Questions?

If you have questions, please open an issue or contact the maintainers.

## References

- [awesome-copilot](https://github.com/github/awesome-copilot) - Inspiration and patterns
- [GitHub Copilot Documentation](https://docs.github.com/en/copilot)

