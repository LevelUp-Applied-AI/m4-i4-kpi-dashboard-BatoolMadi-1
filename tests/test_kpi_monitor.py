from kpi_monitor import get_status
from analysis import connect_db, extract_data, compute_kpis
import json

def test_get_status():
    thresholds = {"green": 100, "yellow": 50}

    assert get_status(120, thresholds) == "green"
    assert get_status(70, thresholds) == "yellow"
    assert get_status(30, thresholds) == "red"


def test_config_load():
    with open("config.json") as f:
        config = json.load(f)

    assert "avg_order_value" in config


def test_kpi_values_exist():
    engine = connect_db()
    data = extract_data(engine)
    kpis = compute_kpis(data)

    assert "avg_order_value" in kpis
    assert "monthly_revenue" in kpis