# WSGI Middleware Project – YourAPI

**Repository:** https://github.com/mikhail2574/sdt-208-5-basic-middleware

This project implements a tiny WSGI framework with global and route-specific middleware.

## How to run

```bash
python run.py
python demo_runner.py
```

## Parts

- **Part 1. Middleware Registration:** `YourAPI.middlewares`, `add_middleware`, and decorator `@app.middleware(type_)`.
- **Part 2. Middleware Execution Chain:** Middlewares applied in reverse registration order; see `_apply_middlewares` in `yourapi/core.py`.
- **Part 3. Middleware Examples:** Implemented in `app.py` (`logging_middleware`, `timing_middleware`, `auth_middleware`, `footer_middleware`) and demo routes.
- **Part 4. Optional:** Class-based middleware interface `BaseMiddleware` in `yourapi/middleware.py` (example `PoweredByHeader`).
- **Part 5. Optional:** Route-specific middleware via `add_route(..., middlewares=[...])`. Demo routes: `/secure/ping` (protected), `/open/ping` (open).

## Demo screenshots

See the `screenshots/` folder (generated from `demo_runner.py` output).
