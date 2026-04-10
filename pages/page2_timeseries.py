from dash import html, dcc
import plotly.express as px

def layout(kpis):

    df = kpis["monthly_revenue"].copy()
    df["month"] = df["month"].astype(str)

    fig = px.line(df, x="month", y="revenue", title="Monthly Revenue Trend")

    return html.Div([
        html.H2("Time Series Analysis"),

        dcc.DatePickerRange(id="date-picker"),

        dcc.Graph(figure=fig)
    ])