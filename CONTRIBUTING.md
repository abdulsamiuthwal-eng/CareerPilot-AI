# Contributing to CareerPilot AI

Thank you for your interest in contributing to **CareerPilot AI**!

## Development Workflow

1. Fork the repository and create a feature branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. Keep environment variables local (`.env` files are ignored via `.gitignore`). Never commit real API keys or database files.
3. Run quality checks before opening a Pull Request:

### Backend Checks
```bash
cd backend
pytest
ruff check .
ruff check --select I,F401 --fix .
black --check .
isort --check-only .
mypy app --ignore-missing-imports
```

### Frontend Checks
```bash
cd careerpilot-frontend
npm run lint
npm run build
```

## Commit Style
Use clear Conventional Commits (`feat:`, `fix:`, `test:`, `style:`, `docs:`, `refactor:`, `chore:`) so CI changelogs remain clean and readable.
