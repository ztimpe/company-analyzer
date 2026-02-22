# GitHub Publishing Guide

This guide walks you through publishing your Company Analyzer library to GitHub.

## Prerequisites

- A GitHub account (create one at https://github.com if you don't have one)
- Git installed on your computer
- Your project ready to publish

## Step 1: Create a New Repository on GitHub

1. Go to https://github.com
2. Click the "+" icon in the top right corner
3. Select "New repository"
4. Fill in the details:
   - **Repository name**: `company-analyzer`
   - **Description**: "A Python library for analyzing publicly traded companies using SEC EDGAR data"
   - **Visibility**: Choose "Public" (for open source) or "Private"
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click "Create repository"

## Step 2: Update Project URLs

Before pushing, update the URLs in your project files:

1. Open `pyproject.toml` and replace `YOUR_USERNAME` with your GitHub username:
   ```toml
   [project.urls]
   Homepage = "https://github.com/ztimpe/company-analyzer"
   Repository = "https://github.com/ztimpe/company-analyzer"
   Issues = "https://github.com/ztimpe/company-analyzer/issues"
   ```

2. Open `README.md` and update the installation instructions:
   ```bash
   git clone https://github.com/ztimpe/company-analyzer.git
   ```

3. Update `SETUP.md` with the same URL

4. Update `CHANGELOG.md` with your repository URL

## Step 3: Initialize Git (if not already done)

```bash
# Navigate to your project directory
cd /path/to/company-analyzer

# Initialize git (skip if already initialized)
git init

# Add all files
git add .

# Create your first commit
git commit -m "Initial commit: Company Analyzer v0.1.0"
```

## Step 4: Connect to GitHub and Push

```bash
# Add your GitHub repository as remote (replace YOUR_USERNAME)
git remote add origin https://github.com/ztimpe/company-analyzer.git

# Verify the remote was added
git remote -v

# Push your code to GitHub
git branch -M main
git push -u origin main
```

## Step 5: Verify on GitHub

1. Go to your repository: `https://github.com/ztimpe/company-analyzer`
2. You should see all your files
3. The README.md will be displayed on the main page

## Step 6: Add Topics (Tags)

1. On your repository page, click the gear icon next to "About"
2. Add topics: `python`, `finance`, `stocks`, `sec-edgar`, `financial-analysis`, `investing`
3. Save changes

## Step 7: Create a Release (Optional but Recommended)

1. Go to your repository on GitHub
2. Click "Releases" on the right sidebar
3. Click "Create a new release"
4. Fill in:
   - **Tag version**: `v0.1.0`
   - **Release title**: `Company Analyzer v0.1.0 - Initial Release`
   - **Description**: Copy from CHANGELOG.md
5. Click "Publish release"

## Step 8: Enable GitHub Actions (Optional)

The automated tests will run automatically on push/PR if you included the `.github/workflows/tests.yml` file.

To check:
1. Go to the "Actions" tab in your repository
2. You should see the workflow running

## Step 9: Add a Description and Website

1. On your repository page, click the gear icon next to "About"
2. Add a description: "Python library for analyzing publicly traded companies using SEC EDGAR data"
3. Add website (if you have one)
4. Check "Releases" and "Packages"
5. Save changes

## Step 10: Share Your Project!

Your library is now public! Share it:

- Add the GitHub URL to your resume/portfolio
- Share on social media
- Submit to Python package indexes (PyPI) later
- Add to awesome lists (e.g., awesome-python)

## Installation for Users

Users can now install your library with:

```bash
git clone https://github.com/ztimpe/company-analyzer.git
cd company-analyzer
pip install -e .
```

## Updating Your Repository

When you make changes:

```bash
# Make your changes
# ...

# Stage changes
git add .

# Commit with a descriptive message
git commit -m "Add feature: XYZ"

# Push to GitHub
git push origin main
```

## Common Issues

### Authentication Failed

If you get authentication errors:
1. Use a Personal Access Token instead of password
2. Go to GitHub Settings → Developer settings → Personal access tokens
3. Generate a new token with `repo` scope
4. Use the token as your password when pushing

### Large Files

If you have large files (>100MB):
- Add them to `.gitignore`
- Use Git LFS for large files if needed
- Keep databases and cache files local only

### Sensitive Information

**NEVER commit:**
- `.env` files (already in .gitignore)
- API keys or passwords
- Personal data
- Database files with real data

## Next Steps

- Set up branch protection rules
- Add collaborators if working with a team
- Create issues for planned features
- Set up a project board for task management
- Consider publishing to PyPI for easier installation

Congratulations! Your library is now on GitHub! 🎉
