import os
from pathlib import Path
import pandas as pd
from dash import Dash, Input, Output, State, ctx, dash_table, dcc, html
import plotly.express as px

import cohort as C


# Public default: invented values, never private customer records.
DATA_PATH = os.environ.get("CHURN_DATA_PATH", str(Path(__file__).with_name("synthetic_demo.csv")))
DEMO = "CHURN_DATA_PATH" not in os.environ
df = pd.read_csv(DATA_PATH)
df["Churn Status"] = df["Churn"].map({0: "Active", 1: "Churned"})
INCOME_OPTS = [{"label": "All income groups", "value": "ALL"}] + [{"label": f"Income group {v}", "value": int(v)} for v in sorted(df["IncomeGroup"].unique())]
CREDIT_OPTS = [{"label": "All credit ratings", "value": "ALL"}] + [{"label": f"Credit rating {v}", "value": int(v)} for v in sorted(df["CreditRating"].unique())]
TENURE_OPTS = [{"label": "All tenures", "value": "ALL"}] + [{"label": t, "value": t} for t in C.TENURE_LABELS]

app = Dash(__name__)
app.title = "Customer Churn Dashboard"

THEMES = {
    "dark": {
        "page": "#111111",
        "card": "#1b1b1b",
        "text": "#f5f5f5",
        "muted": "#b7b7b7",
        "border": "#333333",
        "grid": "#2f2f2f",
        "zero": "#555555",
        "button_label": "Light mode",
    },
    "light": {
        "page": "#f4f6f8",
        "card": "#ffffff",
        "text": "#151515",
        "muted": "#5f6770",
        "border": "#d9dee5",
        "grid": "#e5e9ef",
        "zero": "#9aa3ad",
        "button_label": "Dark mode",
    },
}


def theme_vars(theme_name):
    theme = THEMES.get(theme_name, THEMES["dark"])
    return {
        "--page-bg": theme["page"],
        "--card-bg": theme["card"],
        "--text-color": theme["text"],
        "--muted-color": theme["muted"],
        "--border-color": theme["border"],
        "background": "var(--page-bg)",
        "color": "var(--text-color)",
        "fontFamily": "Arial, sans-serif",
        "minHeight": "100vh",
        "padding": "28px",
    }


CARD_STYLE = {
    "backgroundColor": "var(--card-bg)",
    "border": "1px solid var(--border-color)",
    "borderRadius": "8px",
    "padding": "16px",
}

GRAPH_STYLE = {
    "height": "360px",
    "backgroundColor": "var(--card-bg)",
    "border": "1px solid var(--border-color)",
    "borderRadius": "8px",
}

BUTTON_STYLE = {
    "backgroundColor": "#00a676",
    "border": "0",
    "borderRadius": "8px",
    "color": "white",
    "cursor": "pointer",
    "fontWeight": "700",
    "height": "40px",
    "padding": "0 18px",
}

FILTER_BUTTON_STYLE = {
    "backgroundColor": "transparent",
    "border": "1px solid var(--border-color)",
    "borderRadius": "8px",
    "color": "var(--text-color)",
    "cursor": "pointer",
    "fontWeight": "700",
    "height": "40px",
    "padding": "0 16px",
}

ACTIVE_FILTER_BUTTON_STYLE = {
    **FILTER_BUTTON_STYLE,
    "backgroundColor": "#00a676",
    "border": "1px solid #00a676",
    "color": "white",
}


def kpi_card(label, value_id):
    return html.Div(
        style=CARD_STYLE,
        children=[
            html.Div(label, style={"color": "var(--muted-color)", "fontSize": "13px"}),
            html.Div("-", id=value_id, style={"fontSize": "28px", "fontWeight": "700", "marginTop": "8px"}),
        ],
    )


def clean_figure(fig, theme_name):
    theme = THEMES.get(theme_name, THEMES["dark"])
    fig.update_layout(
        paper_bgcolor=theme["card"],
        plot_bgcolor=theme["card"],
        font={"color": theme["text"]},
        margin={"l": 48, "r": 24, "t": 60, "b": 48},
        legend_title_text="",
    )
    fig.update_xaxes(gridcolor=theme["grid"], zerolinecolor=theme["zero"])
    fig.update_yaxes(gridcolor=theme["grid"], zerolinecolor=theme["zero"])
    return fig


app.layout = html.Div(
    id="page",
    style=theme_vars("dark"),
    children=[
        dcc.Store(id="theme-store", data="dark"),
        html.Div(
            [
                html.Div(
                    [
                        html.H1(
                            "Customer Churn Dashboard",
                            style={"fontSize": "32px", "margin": "0 0 8px"},
                        ),
                        html.Div(
                            "SYNTHETIC PUBLIC DEMO unless CHURN_DATA_PATH is set. Historical private evaluation: 14,973 validated / 27 quarantined. Churn status and cohort filters (income group, credit rating, tenure band) apply to KPIs, table, export and the churn split / revenue / tenure / usage charts; the two churn-rate-by-income/credit charts always show all loaded demo/data rows.",
                            style={"color": "var(--muted-color)", "fontSize": "15px"},
                        ),
                    ]
                ),
                html.Button("Light mode", id="theme-toggle", style=BUTTON_STYLE),
            ],
            style={
                "display": "flex",
                "justifyContent": "space-between",
                "gap": "18px",
                "alignItems": "center",
                "flexWrap": "wrap",
                "marginBottom": "22px",
            },
        ),
        html.Div(
            style={**CARD_STYLE, "marginBottom": "18px"},
            children=[
                html.Div(
                    [
                        html.Div(
                            [
                                html.Label(
                                    "Quick filters",
                                    style={"color": "var(--muted-color)", "fontWeight": "700"},
                                ),
                                html.Div(
                                    [
                                        html.Button("All", id="filter-all", style=ACTIVE_FILTER_BUTTON_STYLE),
                                        html.Button("Active", id="filter-active", style=FILTER_BUTTON_STYLE),
                                        html.Button("Churned", id="filter-churned", style=FILTER_BUTTON_STYLE),
                                    ],
                                    style={
                                        "display": "flex",
                                        "gap": "10px",
                                        "flexWrap": "wrap",
                                        "marginTop": "8px",
                                    },
                                ),
                            ]
                        ),
                        html.Div(
                            [
                                html.Label(
                                    "Churn status",
                                    style={"color": "var(--muted-color)", "fontWeight": "700"},
                                ),
                                dcc.Dropdown(
                                    id="churn-dropdown",
                                    options=[
                                        {"label": "All customers", "value": "ALL"},
                                        {"label": "Active", "value": 0},
                                        {"label": "Churned", "value": 1},
                                    ],
                                    value="ALL",
                                    clearable=False,
                                    style={"color": "#111111", "marginTop": "8px", "width": "260px"},
                                ),
                            ],
                        ),
                    ],
                    style={
                        "display": "flex",
                        "justifyContent": "space-between",
                        "gap": "18px",
                        "alignItems": "end",
                        "flexWrap": "wrap",
                    },
                )
            ],
        ),
        html.Div(
            style={**CARD_STYLE, "marginBottom": "18px"},
            children=[
                html.Label("Customer cohort (attributes only; the churn status filter above does not change the cohort churn rate)",
                           style={"color": "var(--muted-color)", "fontWeight": "700"}),
                html.Div([
                    dcc.Dropdown(id="income-dropdown", options=INCOME_OPTS, value="ALL", clearable=False,
                                 style={"color": "#111111", "width": "230px"}),
                    dcc.Dropdown(id="credit-dropdown", options=CREDIT_OPTS, value="ALL", clearable=False,
                                 style={"color": "#111111", "width": "230px"}),
                    dcc.Dropdown(id="tenure-dropdown", options=TENURE_OPTS, value="ALL", clearable=False,
                                 style={"color": "#111111", "width": "230px"}),
                ], style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "marginTop": "8px"}),
                html.Div(id="cohort-note", style={"color": "var(--muted-color)", "marginTop": "10px", "fontSize": "14px"}),
            ],
        ),
        html.Div(
            [
                kpi_card("Customers (filtered)", "kpi-customers"),
                kpi_card("Cohort churn rate (ignores churn status filter)", "kpi-churn"),
                kpi_card("Avg monthly revenue (filtered)", "kpi-revenue"),
                kpi_card("Avg months in service (filtered)", "kpi-tenure"),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(190px, 1fr))",
                "gap": "14px",
                "marginBottom": "18px",
            },
        ),
        html.Div(
            [
                dcc.Graph(id="churn-pie", style=GRAPH_STYLE, config={"displayModeBar": False}),
                dcc.Graph(id="revenue-bar", style=GRAPH_STYLE, config={"displayModeBar": False}),
                dcc.Graph(id="tenure-hist", style=GRAPH_STYLE, config={"displayModeBar": False}),
                dcc.Graph(id="income-bar", style=GRAPH_STYLE, config={"displayModeBar": False}),
                dcc.Graph(id="credit-bar", style=GRAPH_STYLE, config={"displayModeBar": False}),
                dcc.Graph(id="usage-scatter", style=GRAPH_STYLE, config={"displayModeBar": False}),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(min(360px, 100%), 1fr))",
                "gap": "16px",
                "marginBottom": "20px",
            },
        ),
        html.Div(
            style=CARD_STYLE,
            children=[
                html.Div(
                    [
                        html.H2("Customer Table", style={"fontSize": "22px", "margin": "0"}),
                        html.Div(
                            [
                                html.Button("Download CSV", id="download-button", style=BUTTON_STYLE),
                                dcc.Download(id="download-data"),
                            ]
                        ),
                    ],
                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "justifyContent": "space-between",
                        "gap": "12px",
                        "flexWrap": "wrap",
                        "marginBottom": "14px",
                    },
                ),
                dash_table.DataTable(
                    id="data-table",
                    columns=[{"name": c, "id": c} for c in df.columns],
                    page_size=12,
                    sort_action="native",
                    filter_action="native",
                    style_table={"overflowX": "auto"},
                    style_header={
                        "backgroundColor": "#1b1b1b",
                        "color": "#f5f5f5",
                        "border": "1px solid #333333",
                        "fontWeight": "700",
                    },
                    style_data={
                        "backgroundColor": "#1b1b1b",
                        "color": "#f5f5f5",
                        "border": "1px solid #333333",
                        "whiteSpace": "normal",
                        "height": "auto",
                    },
                    style_filter={
                        "backgroundColor": "#111111",
                        "color": "#f5f5f5",
                        "border": "1px solid #333333",
                    },
                    style_cell={
                        "fontFamily": "Arial, sans-serif",
                        "fontSize": "13px",
                        "maxWidth": "260px",
                        "minWidth": "90px",
                        "padding": "10px",
                        "textAlign": "left",
                    },
                ),
            ],
        ),
    ],
)


@app.callback(
    Output("churn-dropdown", "value"),
    Input("filter-all", "n_clicks"),
    Input("filter-active", "n_clicks"),
    Input("filter-churned", "n_clicks"),
    prevent_initial_call=True,
)
def set_quick_filter(_all_clicks, _active_clicks, _churned_clicks):
    if ctx.triggered_id == "filter-active":
        return 0
    if ctx.triggered_id == "filter-churned":
        return 1
    return "ALL"


@app.callback(
    Output("theme-store", "data"),
    Input("theme-toggle", "n_clicks"),
    State("theme-store", "data"),
    prevent_initial_call=True,
)
def toggle_theme(_clicks, theme_name):
    return "light" if theme_name == "dark" else "dark"


@app.callback(
    Output("page", "style"),
    Output("theme-toggle", "children"),
    Output("filter-all", "style"),
    Output("filter-active", "style"),
    Output("filter-churned", "style"),
    Input("theme-store", "data"),
    Input("churn-dropdown", "value"),
)
def update_shell(theme_name, selected):
    theme = THEMES.get(theme_name, THEMES["dark"])
    all_style = ACTIVE_FILTER_BUTTON_STYLE if selected == "ALL" else FILTER_BUTTON_STYLE
    active_style = ACTIVE_FILTER_BUTTON_STYLE if selected == 0 else FILTER_BUTTON_STYLE
    churned_style = ACTIVE_FILTER_BUTTON_STYLE if selected == 1 else FILTER_BUTTON_STYLE
    return theme_vars(theme_name), theme["button_label"], all_style, active_style, churned_style


@app.callback(
    Output("churn-pie", "figure"),
    Output("revenue-bar", "figure"),
    Output("tenure-hist", "figure"),
    Output("income-bar", "figure"),
    Output("credit-bar", "figure"),
    Output("usage-scatter", "figure"),
    Output("data-table", "data"),
    Output("data-table", "style_header"),
    Output("data-table", "style_data"),
    Output("data-table", "style_filter"),
    Output("kpi-customers", "children"),
    Output("kpi-churn", "children"),
    Output("kpi-revenue", "children"),
    Output("kpi-tenure", "children"),
    Output("cohort-note", "children"),
    Input("churn-dropdown", "value"),
    Input("theme-store", "data"),
    Input("income-dropdown", "value"),
    Input("credit-dropdown", "value"),
    Input("tenure-dropdown", "value"),
)
def update_dashboard(selected, theme_name, income, credit, tenure):
    cohort = C.select_cohort(df, income, credit, tenure)
    dff = C.apply_churn_status(cohort, selected)
    cohort_note, kpi_churn = C.format_summary(C.cohort_summary(df, cohort))

    kpi_customers = f"{len(dff):,}"
    kpi_revenue = f"${dff['MonthlyRevenue'].mean():,.2f}" if len(dff) else "-"
    kpi_tenure = f"{dff['MonthsInService'].mean():.1f}" if len(dff) else "-"

    churn_pie = px.pie(
        dff,
        names="Churn Status",
        title="Churn Split",
        hole=0.45,
        color="Churn Status",
        color_discrete_map={"Active": "#00a676", "Churned": "#ff5c5c"},
        template="plotly_dark",
    )

    revenue_by_churn = (
        dff.groupby("Churn Status", as_index=False)["MonthlyRevenue"]
        .mean()
        .sort_values("MonthlyRevenue", ascending=False)
    )
    revenue_bar = px.bar(
        revenue_by_churn,
        x="Churn Status",
        y="MonthlyRevenue",
        title="Average Monthly Revenue",
        color="Churn Status",
        color_discrete_map={"Active": "#00a676", "Churned": "#ff5c5c"},
        template="plotly_dark",
    )

    tenure_hist = px.histogram(
        dff,
        x="MonthsInService",
        color="Churn Status",
        nbins=30,
        title="Months in Service",
        color_discrete_map={"Active": "#00a676", "Churned": "#ff5c5c"},
        template="plotly_dark",
    )

    income_churn = (
        df.groupby("IncomeGroup", as_index=False)["Churn"]
        .mean()
        .sort_values("IncomeGroup")
    )
    income_churn["Churn Rate"] = income_churn["Churn"] * 100
    income_bar = px.bar(
        income_churn,
        x="IncomeGroup",
        y="Churn Rate",
        title="Churn Rate by Income Group<br><sup>all loaded demo/data rows</sup>",
        color="Churn Rate",
        color_continuous_scale=["#00a676", "#ffcc66", "#ff5c5c"],
        template="plotly_dark",
    )

    credit_churn = (
        df.groupby("CreditRating", as_index=False)["Churn"]
        .mean()
        .sort_values("CreditRating")
    )
    credit_churn["Churn Rate"] = credit_churn["Churn"] * 100
    credit_bar = px.bar(
        credit_churn,
        x="CreditRating",
        y="Churn Rate",
        title="Churn Rate by Credit Rating<br><sup>all loaded demo/data rows</sup>",
        color="Churn Rate",
        color_continuous_scale=["#00a676", "#ffcc66", "#ff5c5c"],
        template="plotly_dark",
    )

    usage_scatter = px.scatter(
        dff,
        x="MonthlyMinutes",
        y="MonthlyRevenue",
        color="Churn Status",
        title="Monthly Usage vs Revenue",
        opacity=0.55,
        color_discrete_map={"Active": "#00a676", "Churned": "#ff5c5c"},
        template="plotly_dark",
    )

    figures = [churn_pie, revenue_bar, tenure_hist, income_bar, credit_bar, usage_scatter]
    for fig in figures:
        clean_figure(fig, theme_name)

    if theme_name == "light":
        tbl_header = {"backgroundColor": "#f4f6f8", "color": "#1b1b1b",
                      "border": "1px solid #d9dee5", "fontWeight": "700"}
        tbl_data = {"backgroundColor": "#ffffff", "color": "#1b1b1b",
                    "border": "1px solid #d9dee5", "whiteSpace": "normal", "height": "auto"}
        tbl_filter = {"backgroundColor": "#f4f6f8", "color": "#1b1b1b",
                      "border": "1px solid #d9dee5"}
    else:
        tbl_header = {"backgroundColor": "#1b1b1b", "color": "#f5f5f5",
                      "border": "1px solid #333333", "fontWeight": "700"}
        tbl_data = {"backgroundColor": "#1b1b1b", "color": "#f5f5f5",
                    "border": "1px solid #333333", "whiteSpace": "normal", "height": "auto"}
        tbl_filter = {"backgroundColor": "#111111", "color": "#f5f5f5",
                      "border": "1px solid #333333"}

    return (churn_pie, revenue_bar, tenure_hist, income_bar, credit_bar, usage_scatter,
            dff.to_dict("records"), tbl_header, tbl_data, tbl_filter,
            kpi_customers, kpi_churn, kpi_revenue, kpi_tenure, cohort_note)


@app.callback(
    Output("download-data", "data"),
    Input("download-button", "n_clicks"),
    State("churn-dropdown", "value"),
    State("income-dropdown", "value"),
    State("credit-dropdown", "value"),
    State("tenure-dropdown", "value"),
    prevent_initial_call=True,
)
def download(_clicks, selected, income, credit, tenure):
    dff = C.apply_churn_status(C.select_cohort(df, income, credit, tenure), selected)
    return dcc.send_data_frame(dff.to_csv, "filtered_customers.csv", index=False)


if __name__ == "__main__":
    app.run(debug=False)
