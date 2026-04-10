import dash
from dash import html, dcc
from dash.dependencies import Input, Output
from analysis import connect_db, extract_data, compute_kpis

# === load data مرة وحدة ===
engine = connect_db()
data = extract_data(engine)
kpis = compute_kpis(data)

app = dash.Dash(__name__)
app.title = "KPI Dashboard"

# === Layout ===
app.layout = html.Div([
    html.H1("Amman Market Dashboard"),

    
    dcc.Dropdown(
        id="city-filter",
        options=[
            {"label": c, "value": c}
            for c in data["customers"]["city"].dropna().unique()
        ],
        placeholder="Select City"
    ),

    dcc.Dropdown(
        id="page-selector",
        options=[
            {"label": "KPI Overview", "value": "page1"},
            {"label": "Time Series", "value": "page2"},
            {"label": "Cohort Analysis", "value": "page3"},
        ],
        value="page1"
    ),

    html.Div(id="page-content")
])

# === Callbacks للتنقل ===
@app.callback(
    Output("page-content", "children"),
    Input("page-selector", "value"),
    Input("city-filter", "value")
)

def render_page(page, city):

    # default
    filtered_kpis = kpis

    # إذا المستخدم اختار مدينة
    if city:
        df = kpis["full_data"]
        df = df[df["city"] == city]

        # نعمل نسخة بسيطة من kpis
        filtered_kpis = kpis.copy()
        filtered_kpis["full_data"] = df

    # routing pages
    if page == "page1":
        from pages.page1_kpi import layout
        return layout(filtered_kpis)

    elif page == "page2":
        from pages.page2_timeseries import layout
        return layout(filtered_kpis)

    elif page == "page3":
        from pages.page3_cohort import layout
        return layout(filtered_kpis)

if __name__ == "__main__":
    app.run(debug=True)