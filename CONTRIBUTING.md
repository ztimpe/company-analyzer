# Contributing to Company Analyzer

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/company-analyzer.git
   cd company-analyzer
   ```
3. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -e ".[dev]"
   ```
4. Set up your SEC identity:
   ```bash
   echo 'EDGAR_IDENTITY="Your Name your.email@example.com"' > .env
   ```

## Development Workflow

1. Create a new branch for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and add tests

3. Run tests to ensure everything works:
   ```bash
   python -m pytest tests/ -v
   ```

4. Format your code:
   ```bash
   black company_analyzer tests
   ruff check company_analyzer tests
   ```

5. Commit your changes:
   ```bash
   git add .
   git commit -m "Add your descriptive commit message"
   ```

6. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

7. Open a Pull Request on GitHub

## Code Style

- Follow PEP 8 guidelines
- Use Black for code formatting (line length: 100)
- Add docstrings to all public functions and classes
- Include type hints where appropriate
- Add comments explaining complex logic (especially financial concepts)

## Testing

- Write unit tests for new functionality
- Ensure all tests pass before submitting PR
- Add integration tests for major features
- Test with multiple tickers to ensure robustness

## Documentation

- Update README.md if adding new features
- Add docstrings with examples
- Update LEARNING_JOURNAL.md for complex financial concepts
- Include code comments for beginner-friendly explanations

## Reporting Issues

When reporting issues, please include:
- Python version
- Operating system
- Steps to reproduce the issue
- Expected vs actual behavior
- Error messages (if any)

## Feature Requests

We welcome feature requests! Please:
- Check if the feature already exists
- Explain the use case
- Provide examples of how it would work
- Consider if it fits the project's scope

## Questions?

Feel free to open an issue for questions or discussions.

Thank you for contributing! 🎉
