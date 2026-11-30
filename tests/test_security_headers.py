import importlib

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.security import add_security_middleware


def _client() -> TestClient:
    app = FastAPI()

    @app.get("/api/thing")
    def thing():
        return {"ok": True}

    add_security_middleware(app, ["testserver"])
    return TestClient(app)


def test_security_headers_on_responses():
    h = _client().get("/api/thing").headers
    csp = h["content-security-policy"]
    assert "default-src 'self'" in csp
    assert "script-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp
    assert "object-src 'none'" in csp
    assert h["x-content-type-options"] == "nosniff"
    assert h["referrer-policy"] == "no-referrer"
    assert h["x-frame-options"] == "DENY"


def test_api_docs_disabled_in_production(monkeypatch):
    import app.main as main

    monkeypatch.setenv("ENV", "production")
    monkeypatch.setattr("app.frontend.mount_frontend", lambda *a, **k: None)
    prod = importlib.reload(main)
    try:
        assert prod.app.docs_url is None
        assert prod.app.redoc_url is None
        assert prod.app.openapi_url is None
    finally:
        monkeypatch.delenv("ENV")
        importlib.reload(main)


def test_api_docs_available_in_development():
    import app.main as main

    assert main.app.docs_url == "/api/docs"
