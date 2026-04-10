import json
import plotly.graph_objects as go
from analysis import connect_db, extract_data, compute_kpis

# === Load config ===
with open("config.json") as f:
    config = json.load(f)

# === Get KPIs ===
engine = connect_db()
data = extract_data(engine)
kpis = compute_kpis(data)

# === Function to assign status ===
def get_status(value, thresholds):
    if value >= thresholds["green"]:
        return "green"
    elif value >= thresholds["yellow"]:
        return "yellow"
    else:
        return "red"

# === KPI values ===

# Average Order Value
aov = float(kpis["avg_order_value"])
aov_status = get_status(aov, config["avg_order_value"])

# Monthly Revenue (آخر شهر)
latest_month_rev = kpis["monthly_revenue"].iloc[-1]["revenue"]
month_status = get_status(latest_month_rev, config["monthly_revenue"])

# Weekly Orders (آخر أسبوع)
latest_week_orders = kpis["weekly_orders"].iloc[-1]["order_id"]
week_status = get_status(latest_week_orders, config["weekly_orders"])


fig1 = go.Figure(go.Indicator(
    mode="gauge+number",
    value=aov,
    title={"text": f"AOV ({aov_status})"},
    gauge={
        "axis": {"range": [0, 150]},
        "steps": [
            {"range": [0, config["avg_order_value"]["yellow"]], "color": "red"},
            {"range": [config["avg_order_value"]["yellow"], config["avg_order_value"]["green"]], "color": "yellow"},
            {"range": [config["avg_order_value"]["green"], 150], "color": "green"},
        ],
    }
))

fig2 = go.Figure(go.Indicator(
    mode="gauge+number",
    value=latest_month_rev,
    title={"text": f"Monthly Revenue ({month_status})"},
    gauge={
        "axis": {"range": [0, 6000]},
        "steps": [
            {"range": [0, config["monthly_revenue"]["yellow"]], "color": "red"},
            {"range": [config["monthly_revenue"]["yellow"], config["monthly_revenue"]["green"]], "color": "yellow"},
            {"range": [config["monthly_revenue"]["green"], 6000], "color": "green"},
        ],
    }
))

fig3 = go.Figure(go.Indicator(
    mode="gauge+number",
    value=latest_week_orders,
    title={"text": f"Weekly Orders ({week_status})"},
    gauge={
        "axis": {"range": [0, 60]},
        "steps": [
            {"range": [0, config["weekly_orders"]["yellow"]], "color": "red"},
            {"range": [config["weekly_orders"]["yellow"], config["weekly_orders"]["green"]], "color": "yellow"},
            {"range": [config["weekly_orders"]["green"], 60], "color": "green"},
        ],
    }
))

# === Combine figures into one with dropdown ===

fig = go.Figure()

# add all traces
fig.add_trace(fig1.data[0])  # AOV
fig.add_trace(fig2.data[0])  # Monthly
fig.add_trace(fig3.data[0])  # Weekly

# initially show only first
fig.data[0].visible = True
fig.data[1].visible = False
fig.data[2].visible = False

# dropdown menu
fig.update_layout(
    updatemenus=[
        {
            "buttons": [
                {
                    "label": "AOV",
                    "method": "update",
                    "args": [{"visible": [True, False, False]}],
                },
                {
                    "label": "Monthly Revenue",
                    "method": "update",
                    "args": [{"visible": [False, True, False]}],
                },
                {
                    "label": "Weekly Orders",
                    "method": "update",
                    "args": [{"visible": [False, False, True]}],
                },
            ],
            "direction": "down",
        }
    ],
    title="KPI Monitor Dashboard"
)

with open("output/kpi_monitor.html", "w", encoding="utf-8") as f:
    f.write("<html><head><title>KPI Monitor</title></head><body>")
    f.write("<h1>Amman Market KPI Monitor</h1>")

    fig.write_html("output/kpi_monitor.html")

    f.write("</body></html>")

print("✅ KPI Monitor created!")