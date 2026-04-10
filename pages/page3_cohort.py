from dash import html, dcc
import plotly.express as px

def layout(kpis):

    df = kpis["revenue_by_category"]

    fig = px.bar(df, x="category", y="revenue", title="Revenue by Category")

    return html.Div([
        html.H2("Cohort Analysis"),
        dcc.Graph(figure=fig)
    ])