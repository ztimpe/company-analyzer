# Setup Guide

This guide will help you get Company Analyzer up and running on your machine.

## Prerequisites

- Python 3.9 or higher
- pip (Python package installer)
- Git

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ztimpe/company-analyzer.git
cd company-analyzer
```

### 2. Create a Virtual Environment (Recommended)

**On macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**On Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install the Package

```bash
pip install -e .
```

This installs the package in "editable" mode, meaning changes to the code will be reflected immediately.

### 4. Set Up SEC Identity

The SEC requires you to identify yourself when accessing their data.

**Option 1: Environment Variable (Recommended)**

Create a `.env` file in the project root:

```bash
echo 'EDGAR_IDENTITY="Your Name your.email@example.com"' > .env
```

**Option 2: Pass Directly in Code**

```python
from company_analyzer import CompanyAnalyzer

analyzer = CompanyAnalyzer("AAPL", identity="Your Name your.email@example.com")
```

### 5. Verify Installation

Run a quick test:

```python
from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Test with Apple
analyzer = CompanyAnalyzer("AAPL")
info = analyzer.company_info
print(f"Success! Analyzing: {info['name']}")
```

## Development Setup

If you plan to contribute or modify the code:

### 1. Install Development Dependencies

```bash
pip install -e ".[dev]"
```

This includes:
- pytest (testing)
- hypothesis (property-based testing)
- black (code formatting)
- ruff (linting)
- ipython (interactive shell)

### 2. Run Tests

```bash
python -m pytest tests/ -v
```

### 3. Format Code

```bash
black company_analyzer tests
ruff check company_analyzer tests
```

## Troubleshooting

### "No module named 'company_analyzer'"

Make sure you:
1. Activated your virtual environment
2. Ran `pip install -e .` from the project root

### "SEC identity is required"

You need to set up your EDGAR_IDENTITY. See Step 4 above.

### "Database is locked"

You have multiple processes accessing the same database. See the [README Caching section](README.md#caching) for solutions.

### Import errors for dependencies

Try reinstalling:
```bash
pip install --upgrade -e .
```

## Next Steps

- Read the [README](README.md) for usage examples
- Check out the [examples/](examples/) directory
- Read [LEARNING_JOURNAL.md](LEARNING_JOURNAL.md) for financial concepts
- See [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute

## Getting Help

- Open an issue on GitHub
- Check existing issues for solutions
- Read the documentation in the code (extensive docstrings)

Happy analyzing! 📊
