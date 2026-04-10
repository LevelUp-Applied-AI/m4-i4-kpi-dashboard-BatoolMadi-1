import os
import pandas as pd
import plotly.express as px
from analysis import connect_db, extract_data, compute_kpis

# ======================
# Load Data
# ======================
engine = connect_db()
data = extract_data(engine)
kpis = compute_kpis(data)

os.makedirs("output", exist_ok=True)

# ======================
# 1. Monthly Revenue (Line)
# ======================

monthly_revenue = kpis["monthly_revenue"].copy()
monthly_revenue["month"] = monthly_revenue["month"].dt.to_timestamp()

fig1 = px.line(
    monthly_revenue,
    x="month",
    y="revenue",
    title="Monthly Revenue Trend",
    markers=True
)
fig1.update_layout(xaxis_title="Month", yaxis_title="Revenue")

# ======================
# 2. Weekly Orders (Line)
# ======================
weekly_orders = kpis["weekly_orders"].copy()
weekly_orders["week"] = weekly_orders["week"].dt.to_timestamp()

fig2 = px.line(
    weekly_orders,
    x="week",
    y="order_id",   # مهم حسب بياناتك
    title="Weekly Order Volume",
    markers=True
)

# ======================
# 3. Revenue by City (Bar)
# ======================
fig3 = px.bar(
    kpis["revenue_by_city"],
    x="city",
    y="revenue",
    title="Revenue by City"
)

# ======================
# 4. Average Order Value (Single KPI)
# ======================
aov_value = kpis["avg_order_value"]

aov_df = pd.DataFrame({
    "metric": ["Average Order Value"],
    "value": [aov_value]
})

fig4 = px.bar(
    aov_df,
    x="metric",
    y="value",
    title="Average Order Value"
)

# ======================
# 5. Revenue by Category (Bar)
# ======================
fig5 = px.bar(
    kpis["revenue_by_category"],
    x="category",
    y="revenue",
    title="Revenue by Category"
)

# ======================
# Save Dashboard
# ======================
with open("output/dashboard.html", "w", encoding="utf-8") as f:
    f.write("<html><head><title>KPI Dashboard</title></head><body>")

    f.write("<h1>Amman Market KPI Dashboard</h1>")

    f.write(fig1.to_html(full_html=False, include_plotlyjs="cdn"))
    f.write(fig2.to_html(full_html=False))
    f.write(fig3.to_html(full_html=False))
    f.write(fig4.to_html(full_html=False))
    f.write(fig5.to_html(full_html=False))

    f.write("</body></html>")

print("✅ Dashboard created: output/dashboard.html")