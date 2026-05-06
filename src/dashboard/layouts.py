from __future__ import annotations

from dash import dcc, html
import dash_bootstrap_components as dbc


def build_layout(default_start: str | None, default_end: str | None, airline_options: list[dict], airport_options: list[dict]) -> dbc.Container:
    return dbc.Container(
        [
            html.H2("Projeto Final - Dashboard Interativo de Voos no Brasil"),
            html.P("Análise de pontualidade, cancelamentos, sazonalidade e efeito de clima."),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.Label("Período"),
                            dcc.DatePickerRange(
                                id="flt-date-range",
                                start_date=default_start,
                                end_date=default_end,
                            ),
                        ],
                        md=4,
                    ),
                    dbc.Col(
                        [
                            html.Label("Companhias"),
                            dcc.Dropdown(
                                id="flt-airline",
                                options=airline_options,
                                multi=True,
                                placeholder="Selecione companhias",
                            ),
                        ],
                        md=4,
                    ),
                    dbc.Col(
                        [
                            html.Label("Aeroporto de origem"),
                            dcc.Dropdown(
                                id="flt-origin",
                                options=airport_options,
                                multi=True,
                                placeholder="Selecione aeroportos",
                            ),
                        ],
                        md=4,
                    ),
                ],
                className="mb-3",
            ),
            dcc.Tabs(
                id="main-tabs",
                value="tab-overview",
                children=[
                    dcc.Tab(
                        label="Dashboard 1 - Visão Geral",
                        value="tab-overview",
                        children=[
                            dbc.Row(
                                [
                                    dbc.Col(dbc.Card(dbc.CardBody([html.H6("Total de voos"), html.H4(id="kpi-total")])), md=2),
                                    dbc.Col(
                                        dbc.Card(dbc.CardBody([html.H6("Taxa de atraso"), html.H4(id="kpi-delay-rate")])),
                                        md=2,
                                    ),
                                    dbc.Col(
                                        dbc.Card(dbc.CardBody([html.H6("Taxa de cancelamento"), html.H4(id="kpi-cancel-rate")])),
                                        md=2,
                                    ),
                                    dbc.Col(
                                        dbc.Card(dbc.CardBody([html.H6("Atraso médio"), html.H4(id="kpi-avg-delay")])),
                                        md=2,
                                    ),
                                    dbc.Col(
                                        dbc.Card(dbc.CardBody([html.H6("Rota mais crítica"), html.H4(id="kpi-critical-route")])),
                                        md=4,
                                    ),
                                ],
                                className="mb-3",
                            ),
                            dbc.Row(
                                [
                                    dbc.Col(dcc.Graph(id="ov-delay-month"), md=6),
                                    dbc.Col(dcc.Graph(id="ov-cancel-airline"), md=6),
                                ]
                            ),
                            dbc.Row([dbc.Col(dcc.Graph(id="ov-top-routes"), md=12)]),
                        ],
                    ),
                    dcc.Tab(
                        label="Dashboard 2 - Exploração Interativa",
                        value="tab-explore",
                        children=[
                            dbc.Row(
                                [
                                    dbc.Col(dcc.Graph(id="ex-delay-hour"), md=6),
                                    dbc.Col(dcc.Graph(id="ex-box-airline"), md=6),
                                ]
                            ),
                            dbc.Row(
                                [
                                    dbc.Col(dcc.Graph(id="ex-weather-delay"), md=6),
                                    dbc.Col(dcc.Graph(id="ex-heat-dow-hour"), md=6),
                                ]
                            ),
                            dbc.Row([dbc.Col(dcc.Graph(id="ex-origin-ranking"), md=12)]),
                        ],
                    ),
                ],
            ),
        ],
        fluid=True,
    )
