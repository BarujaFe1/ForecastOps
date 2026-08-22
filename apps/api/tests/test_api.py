from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_demo_summary():
    r = client.get("/api/demo")
    assert r.status_code == 200
    body = r.json()
    assert body["rows"] == 365
    assert "units_sold" in body["columns"]


def test_methodology():
    r = client.get("/api/methodology")
    assert r.status_code == 200
    assert "mvp_methods" in r.json()


def test_forecast_holt_winters():
    r = client.post(
        "/api/forecast",
        json={
            "model": "holt_winters",
            "horizon_days": 28,
            "metric": "units_sold",
            "confidence_level": 0.8,
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert len(body["forecast"]) == 28
    assert "backtest" in body
    assert body["backtest"]["folds"] >= 1
    assert "disclaimer" in body


def test_models_compare():
    r = client.get("/api/models/compare")
    assert r.status_code == 200
    body = r.json()
    assert len(body["models"]) == 4


def test_scenario():
    r = client.post(
        "/api/scenario",
        json={
            "demand_shock_pct": 0.15,
            "lead_time_days": 7,
            "service_level": 0.95,
            "current_stock": 120,
            "model": "holt_winters",
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert "recommended_order_qty" in body
    assert len(body["decision_cards"]) >= 1
