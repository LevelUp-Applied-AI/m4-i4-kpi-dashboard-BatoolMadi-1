from dash import html, dcc
import plotly.graph_objects as go

def layout(kpis):

    aov = float(kpis["avg_order_value"])

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=aov,
        title={"text": "Average Order Value"},
        gauge={"axis": {"range": [0, 150]}}
    ))

    return html.Div([
        html.H2("KPI Overview"),
        dcc.Graph(figure=fig)
    ])