# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in **CareerPilot AI**, please report it responsibly instead of opening a public issue:

- **Contact:** abdulsamiuthwal@gmail.com
- **Subject:** `[Security] CareerPilot AI Vulnerability Report`

Please include a clear description of the issue, steps to reproduce, and potential impact. Reports are reviewed promptly.

## Production Hardening Checklist

- Replace all placeholder secrets under `infra/secrets/` before deploying to production.
- Never commit `.env` files, SQLite databases (`*.db`), or uploaded resume artifacts (`backend/storage/`).
- Enable HTTPS/TLS termination at Ingress/Nginx before exposing authentication or resume APIs externally.
