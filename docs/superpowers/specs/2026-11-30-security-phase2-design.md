# Security Hardening Phase 2 Design

**Date:** 2026-11-30
**Status:** Approved
**Author:** Claude + User

## Why
Follow-up to Phase 1 (v0.4.0, verified on prod 2026-11-30). Remaining review items are
defence-in-depth: limit blast radius if something else breaks, cap abuse of expensive
endpoints, and update vulnerable frontend packages. Encryption at rest is deferred (DB not exposed).

## Design
1. **Non-root production image:** `Dockerfile` creates user `grove` (uid 1000) and runs as it.
   Dev image unchanged (bind mounts owned by the host user).
2. **Security headers** (`app/security.py`, all responses):
   `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline';
   img-src 'self' data:; font-src 'self' data:; connect-src 'self'; object-src 'none';
   base-uri 'self'; frame-ancestors 'none'; form-action 'self'`,
   `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`.
   (No inline scripts in the build; charts/spinner use inline styles.)
3. **API docs off in production** (`docs_url`, `redoc_url`, `openapi_url` = None when `ENV=production`).
4. **Input limits:**
   - Uploads (payee/category import): max 5 MB → 413.
   - `limit` 1..10000, `skip` ≥ 0 on list endpoints (transactions, holdings, sync runs) → 422.
   - Report date spans ≤ 20 years → 422.
   - `days_back` 1..3650.
   - Manual sync triggers: at most one per config per 30 s → 429.
   - Merge with `source == target` → 400.
5. **CSV export:** cells starting with `= + - @ \t \r` are prefixed with `'` (formula injection).
6. **Deferred minors from Phase 1:** compare download tokens as bytes (non-ASCII → 404 not 500);
   purge stale download tokens; document that `ALLOWED_HOSTS=*` disables protections.
7. **Build/dev hygiene:** `.dockerignore` (.env, backups, node_modules, .git…); Vite dev server
   `allowedHosts` from `ALLOWED_HOSTS` env instead of `true`; `npm audit fix` (non-breaking).

## Non-Goals
Encryption at rest; authentication; non-root dev image.
