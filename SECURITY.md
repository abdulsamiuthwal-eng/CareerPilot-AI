# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in **CareerPilot AI**, please report it responsibly instead of opening a public issue:

- **Contact:** abdulsamiuthwal@gmail.com
- **Subject:** `[Security] CareerPilot AI Vulnerability Report`

Please include a clear description of the issue, steps to reproduce, and potential impact. Reports are reviewed promptly.

## Production Hardening Checklist

- Provision production secrets outside the repository; local files under `infra/secrets/` are ignored by Git.
- Rotate any credentials that were previously committed. Removing them from the current tree does not remove them from Git history.
- Set a randomly generated `JWT_SECRET_KEY` of at least 32 bytes through a secret manager or mounted secret file; production startup rejects missing, short, and known placeholder values.
- Never commit `.env` files, SQLite databases (`*.db`), or uploaded resume artifacts (`backend/storage/`).
- Enable HTTPS/TLS termination at Ingress/Nginx before exposing authentication or resume APIs externally.
