import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routes import account as account_routes
from app.api.routes import holding as holding_routes
from app.api.routes import payee as payee_routes
from app.api.routes import report as report_routes
from app.api.routes import sync as sync_routes
from app.api.routes import transaction as transaction_routes
from app.db import get_db
from app.models import Account, Org, SyncConfig


@pytest.fixture
def client(db, monkeypatch):
    db.add(SyncConfig(name="simplefin", provider_name="simplefin", config={}))
    db.add(Org(id="org-1", name="Bank", domain="bank.com"))
    db.add(Account(id="ACT-1", name="Checking", org_id="org-1"))
    db.commit()
    monkeypatch.setattr(sync_routes.manager, "run_sync", lambda *a, **k: None)
    sync_routes._last_trigger.clear()
    api = FastAPI()
    for prefix, module in [
        ("transaction", transaction_routes),
        ("holding", holding_routes),
        ("sync", sync_routes),
        ("report", report_routes),
        ("account", account_routes),
        ("payee", payee_routes),
    ]:
        api.include_router(module.router, prefix=f"/api/{prefix}")
    api.dependency_overrides[get_db] = lambda: db
    return TestClient(api)


@pytest.mark.parametrize(
    "path",
    [
        "/api/transaction?limit=0",
        "/api/transaction?limit=10001",
        "/api/transaction?skip=-1",
        "/api/holding?limit=10001",
        "/api/sync/simplefin/runs?limit=10001",
    ],
)
def test_paging_bounds(client, path):
    assert client.get(path).status_code == 422


def test_paging_within_bounds_ok(client):
    assert client.get("/api/transaction?limit=10000&skip=0").status_code == 200


def test_report_span_capped(client):
    r = client.get(
        "/api/report?report_type=category_trends&start=1900-01-01T00:00:00Z&end=2026-01-01T00:00:00Z"
    )
    assert r.status_code == 422


def test_days_back_capped(client):
    assert client.post("/api/sync/simplefin/trigger-from-date?days_back=3651").status_code == 422


def test_sync_trigger_cooldown(client):
    assert client.post("/api/sync/simplefin/trigger").status_code == 200
    assert client.post("/api/sync/simplefin/trigger").status_code == 429
    assert client.post("/api/sync/trigger").status_code == 429
    assert client.post("/api/sync/simplefin/trigger-from-date?days_back=1").status_code == 429


def test_merge_into_itself_rejected(client):
    r = client.post(
        "/api/account/merge", json={"source_account_id": "ACT-1", "target_account_id": "ACT-1"}
    )
    assert r.status_code == 400


def test_import_upload_size_capped(client):
    big = b"name,category\n" + b"x" * (5 * 1024 * 1024)
    r = client.post("/api/payee/import", files={"file": ("p.csv", big, "text/csv")})
    assert r.status_code == 413


def test_sync_cooldown_expires(client, monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(sync_routes.time, "monotonic", lambda: now[0])
    assert client.post("/api/sync/simplefin/trigger").status_code == 200
    now[0] += sync_routes.SYNC_TRIGGER_COOLDOWN_SECONDS + 0.1
    assert client.post("/api/sync/simplefin/trigger").status_code == 200


def test_sync_cooldown_is_short():
    assert sync_routes.SYNC_TRIGGER_COOLDOWN_SECONDS <= 10
