Run all checks for the VeggieFriend project and report results.

## Frontend checks (run from `frontend/`)

1. TypeScript — `npx tsc --noEmit`
2. ESLint — `npm run lint`

## Backend checks (run from `backend/`)

Syntax-check all Python source files:
```
find app -name "*.py" ! -path "*/__pycache__/*" | sort | xargs .venv/bin/python -m py_compile
```
If the command produces no output, all files passed. Any output means a syntax error — show the file and error.

Also verify key imports load correctly:
```
.venv/bin/python -c "from app.main import app; from app.agent import generate_pool_async; from app.mcp.state_server import mcp; print('imports ok')"
```

## Report format

Show a clear pass/fail summary for each check. If any check fails, show the error output and stop — do not continue to the next check.
