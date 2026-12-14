# Eclipsebound: Ashen Throne — Security Policy

**Document Version:** 1.0  
**Date:** 2026-12-14

---

## Supported Versions

| Version | Supported          |
|---------|--------------------|
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

---

## Reporting a Vulnerability

We take the security of Eclipsebound: Ashen Throne seriously. If you believe you have found a security vulnerability, please report it to us as described below.

### How to Report

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via:

- **Email:** security@eclipsebound.game (placeholder)
- **GitHub Security Advisories:** Use the "Report a vulnerability" feature in the GitHub repository Security tab

### What to Include

Please include as much of the following as possible:

- Type of issue (e.g., buffer overflow, SQL injection, cross-site scripting, etc.)
- Full paths of source file(s) related to the vulnerability
- Location of the affected source code (tag/branch/commit or direct URL)
- Any special configuration required to reproduce the issue
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the vulnerability, including how an attacker might exploit it

### What to Expect

1. You will receive an acknowledgment within 48 hours
2. We will investigate the issue and provide regular updates
3. If confirmed, we will work on a fix and coordinate disclosure with you
4. You will be credited in our security advisories (if desired)

---

## Security Considerations for Eclipsebound

Eclipsebound: Ashen Throne is a single-player, offline game. As such, the attack surface is minimal:

- **No network code** — The game does not connect to the internet
- **No user accounts** — No authentication or personal data collection
- **No microtransactions** — No payment processing
- **No user-generated content** — No uploads or downloads from users
- **Local saves only** — Save files are stored locally in SQLite format

### Potential Security Considerations

1. **Save file tampering** — Save files are stored locally and could be modified by the user. This is a single-player game, so this only affects the individual player's experience.

2. **Python/Pygame vulnerabilities** — The game uses Python and Pygame. Keep these updated to benefit from security patches.

3. **PyInstaller bundling** — The Windows EXE bundles Python and Pygame. Keep PyInstaller updated to benefit from security fixes.

4. **No sensitive data** — The game does not collect, store, or transmit personal information.

---

## Security Best Practices for Contributors

- Do not commit API keys, passwords, or secrets to the repository
- Use environment variables for any configuration
- Validate all user input (though the game has minimal user input)
- Keep dependencies updated
- Review pull requests carefully
- Report security concerns privately

---

## Disclosure Policy

We follow responsible disclosure practices:

1. We will acknowledge receipt of your report within 48 hours
2. We will provide an initial assessment within 7 days
3. We will work on a fix and provide estimated timelines
4. We will coordinate public disclosure with you
5. We will credit you in our security advisory (unless you request anonymity)

---

## Contact

For security-related questions, please open a private GitHub Security Advisory or contact the maintainer through GitHub.

---

**END OF DOCUMENT**
