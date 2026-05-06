from __future__ import annotations

import pandas as pd
import plotly.express as px
from dash import Input, Output


def filter_df(df: pd.DataFrame, start_date: str | None, end_date: str | None, airlines: list[str] | None, origins: list[str] | None) -> pd.DataFrame:
    out = df.copy()
    if start_date:
        out = out[out["dt_sched"] >= pd.to_datetime(start_date)]
    if end_date:
        out = out[out["dt_sched"] <= pd.to_datetime(end_date) + pd.Timedelta(days=1)]
    if airlines:
        out = out[out["airline"].isin(airlines)]
    if origins:
        out = out[out["origin_icao"].isin(origins)]
    return out


def register_callbacks(app, df: pd.DataFrame) -> None:
    @app.callback(
        Output("kpi-total", "children"),
        Output("kpi-delay-rate", "children"),
        Output("kpi-cancel-rate", "children"),
        Output("kpi-avg-delay", "children"),
        Output("kpi-critical-route", "children"),
        Output("ov-delay-month", "figure"),
        Output("ov-cancel-airline", "figure"),
        Output("ov-top-routes", "figure"),
        Output("ex-delay-hour", "figure"),
        Output("ex-box-airline", "figure"),
        Output("ex-weather-delay", "figure"),
        Output("ex-heat-dow-hour", "figure"),
        Output("ex-origin-ranking", "figure"),
        Input("flt-date-range", "start_date"),
        Input("flt-date-range", "end_date"),
        Input("flt-airline", "value"),
        Input("flt-origin", "value"),
    )
    def update_dashboard(start_date, end_date, airlines, origins):
        filtered = filter_df(df, start_date, end_date, airlines, origins)
        if filtered.empty:
            empty = px.scatter(title="Sem dados para os filtros selecionados")
            return ("0", "0%", "0%", "0 min", "-", empty, empty, empty, empty, empty, empty, empty, empty)

        total = len(filtered)
        delay_rate = filtered["is_delayed"].mean()
        cancel_rate = filtered["is_cancelled"].mean()
        avg_delay = filtered["delay_minutes"].mean()
        filtered["route"] = filtered["origin_icao"].fillna("NA") + " -> " + filtered["dest_icao"].fillna("NA")
        worst_route = (
            filtered.groupby("route")["is_delayed"].mean().sort_values(ascending=False).index[0]
            if filtered["route"].notna().any()
            else "-"
        )

        monthly = (
            filtered.dropna(subset=["month"])
            .groupby("month")["is_delayed"]
            .mean()
            .reset_index(name="delay_rate")
        )
        fig_ov_month = px.line(monthly, x="month", y="delay_rate", title="Taxa de atraso por mês")

        by_airline_cancel = (
            filtered.groupby("airline")["is_cancelled"]
            .mean()
            .sort_values(ascending=False)
            .head(10)
            .reset_index(name="cancel_rate")
        )
        fig_ov_cancel = px.bar(by_airline_cancel, x="airline", y="cancel_rate", title="Taxa de cancelamento por companhia")

        routes = (
            filtered.groupby("route")
            .agg(total=("route", "size"), delay_rate=("is_delayed", "mean"))
            .sort_values(["delay_rate", "total"], ascending=[False, False])
            .head(15)
            .reset_index()
        )
        fig_ov_routes = px.bar(routes, x="route", y="delay_rate", color="total", title="Top rotas críticas")

        by_hour = filtered.groupby("hour")["is_delayed"].mean().reset_index(name="delay_rate")
        fig_ex_hour = px.line(by_hour, x="hour", y="delay_rate", markers=True, title="Atraso por hora do dia")

        fig_ex_box = px.box(filtered, x="airline", y="delay_minutes", points=False, title="Distribuição de atrasos por companhia")

        if "wx_precipitation_mm" in filtered.columns:
            weather = filtered.copy()
            weather["wx_precipitation_mm"] = pd.to_numeric(weather["wx_precipitation_mm"], errors="coerce")
            weather = weather.dropna(subset=["wx_precipitation_mm"])
            fig_ex_weather = px.scatter(
                weather.sample(min(5000, len(weather))),
                x="wx_precipitation_mm",
                y="delay_minutes",
                title="Relação entre precipitação e atraso",
            )
        else:
            fig_ex_weather = px.scatter(title="Clima não disponível")

        heat = (
            filtered.groupby(["day_of_week", "hour"])["is_delayed"]
            .mean()
            .reset_index(name="delay_rate")
        )
        fig_ex_heat = px.density_heatmap(
            heat,
            x="hour",
            y="day_of_week",
            z="delay_rate",
            title="Heatmap de atraso (dia da semana x hora)",
        )

        origin_rank = (
            filtered.groupby("origin_icao")
            .agg(total=("origin_icao", "size"), delay_rate=("is_delayed", "mean"))
            .sort_values(["delay_rate", "total"], ascending=[False, False])
            .head(20)
            .reset_index()
        )
        fig_ex_origin = px.bar(
            origin_rank,
            x="origin_icao",
            y="delay_rate",
            color="total",
            title="Ranking de aeroportos de origem por taxa de atraso",
        )

        return (
            f"{total:,}",
            f"{delay_rate:.2%}",
            f"{cancel_rate:.2%}",
            f"{avg_delay:.1f} min",
            worst_route,
            fig_ov_month,
            fig_ov_cancel,
            fig_ov_routes,
            fig_ex_hour,
            fig_ex_box,
            fig_ex_weather,
            fig_ex_heat,
            fig_ex_origin,
        )
