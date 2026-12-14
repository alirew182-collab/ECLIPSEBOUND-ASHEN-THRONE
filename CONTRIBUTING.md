# Eclipsebound: Ashen Throne — Contributing Guide

**Document Version:** 1.0  
**Date:** 2026-12-14

---

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [How to Contribute](#how-to-contribute)
3. [Development Setup](#development-setup)
4. [Coding Standards](#coding-standards)
5. [Testing](#testing)
6. [Submitting Changes](#submitting-changes)
7. [Bug Reports](#bug-reports)
8. [Feature Requests](#feature-requests)
9. [License](#license)

---

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md). All contributors are expected to uphold these standards.

---

## How to Contribute

We welcome contributions from the community! Whether you're fixing bugs, adding features, improving documentation, or translating the game, your help is appreciated.

### Ways to Contribute

- **Bug fixes** — Fix issues reported in GitHub Issues
- **Feature implementation** — Implement features from the Roadmap
- **Documentation** — Improve existing docs or write new ones
- **Translation** — Help translate the game into new languages
- **Testing** — Test on different hardware and report issues
- **Art and audio** — Contribute original art or audio assets

---

## Development Setup

### Prerequisites

- Python 3.12+
- Pygame 2.6.1
- Git

### Setup Steps

```bash
# Clone the repository
git clone https://github.com/your-username/eclipsebound.git
cd eclipsebound

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run the game
python main.py
```

### Building for Windows

```bash
# Install PyInstaller
pip install pyinstaller

# Build
python -m pyinstaller --noconsole --onefile --name "Eclipsebound" --add-data "assets;assets" --add-data "data;data" --add-data "localization;localization" --icon assets/gfx/app_icon.png main.py

# Output: dist/Eclipsebound.exe
```

### Building for Android

```bash
# Install Buildozer
pip install buildozer

# Install Android SDK/NDK (see Android Studio documentation)

# Build
buildozer android debug

# Output: bin/*.apk
```

---

## Coding Standards

### Python Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Use docstrings for public classes and methods
- Keep functions small and focused
- Use meaningful variable names

### File Organization

- One class per file (when possible)
- Related functionality in same package
- Configuration in config.py
- Game data in JSON files under data/
- Translations in localization/

### Commit Message Format

```
type: Short description

Longer description if needed.

Fixes #issue-number
```

Types: feat, fix, docs, style, refactor, test, chore

Example:
```
feat: add new weapon type sword

Adds sword weapon type with attack stats and rarity system.

Fixes #42
```

---

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest tests/test_combat.py

# Run with coverage
python -m pytest --cov=.
```

### Writing Tests

- Tests should be in the tests/ directory
- Use pytest framework
- Test one thing per test function
- Use descriptive test names
- Mock external dependencies when needed

### Manual Testing Checklist

Before submitting a PR:

- [ ] Game launches without errors
- [ ] Character creation works
- [ ] Combat system functions
- [ ] Save/load works
- [ ] All UI screens open
- [ ] No memory leaks during extended play
- [ ] No crashes on window resize

---

## Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Test your changes
5. Commit your changes (`git commit -m "type: description"`)
6. Push to your branch (`git push origin feature/your-feature`)
7. Open a Pull Request

### Pull Request Requirements

- [ ] Linked to an issue (if applicable)
- [ ] Includes tests (if adding functionality)
- [ ] Includes documentation updates (if changing behavior)
- [ ] Passes all existing tests
- [ ] Follows coding standards
- [ ] Descriptive PR title and description

---

## Bug Reports

Please use the [Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.md).

Include:
- Steps to reproduce
- Expected behavior
- Actual behavior
- Screenshots (if applicable)
- System specifications
- Game version

---

## Feature Requests

Please use the [Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.md).

Include:
- Description of the feature
- Use case
- Implementation suggestions (optional)
- Why this feature would benefit the game

---

## License

By contributing to Eclipsebound: Ashen Throne, you agree that your contributions will be licensed under the MIT License.

---

## Contact

For questions about contributing, open an issue or contact the maintainer through GitHub.

---

**Thank you for contributing to Eclipsebound: Ashen Throne!**
