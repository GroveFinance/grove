# Security Hardening Phase 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans.

**Spec:** `docs/superpowers/specs/2026-11-30-security-phase2-design.md`
**Tests:** `docker run --rm -v /data/compose/grove-dev:/app -w /app grove-dev-app sh -c 'python -m pytest -q -p no:warnings tests'`

## Review Focus
1. CSP must not break any page (charts, theme, dialogs) — check every page for CSP console errors.
2. Production image must start as non-root and still serve `/app/frontend/dist`.
3. Frontend's own requests must stay within the new limits (largest `limit` used by the UI).
4. Sync cooldown must not block the normal flow (startup sync then a manual sync a minute later).

### Task 1: Security headers + docs off in prod — tests `tests/test_security_headers.py`
### Task 2: Input limits (uploads, paging, report spans, days_back, sync cooldown, self-merge) — tests `tests/test_input_limits.py`
### Task 3: CSV formula escaping + download-token fixes — tests in existing modules
### Task 4: Non-root Dockerfile, .dockerignore, Vite allowedHosts, npm audit fix — verify by build + running prod image
### Task 5: Docs (README/CLAUDE.md ALLOWED_HOSTS=* warning), live checks, final review
