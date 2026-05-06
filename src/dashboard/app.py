from __future__ import annotations

from pathlib import Path

import dash
import dash_bootstrap_components as dbc
import pandas as pd

from src.dashboard.callbacks import register_callbacks
from src.dashboard.layouts import build_layout

DATA_PATH = Path("data/processed/flights_integrated.parquet")


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo {DATA_PATH} não encontrado. Execute os scripts de coleta e pipeline antes do dashboard."
        )
    df = pd.read_parquet(DATA_PATH)
    if "dt_sched" in df.columns:
        df["dt_sched"] = pd.to_datetime(df["dt_sched"], errors="coerce")
    if "month" not in df.columns and "dt_sched" in df.columns:
        df["month"] = df["dt_sched"].dt.to_period("M").astype("string")
    if "hour" not in df.columns and "dt_sched" in df.columns:
        df["hour"] = df["dt_sched"].dt.hour
    if "day_of_week" not in df.columns and "dt_sched" in df.columns:
        df["day_of_week"] = df["dt_sched"].dt.day_name()
    return df


def create_app() -> dash.Dash:
    df = load_data()
    app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
    app.title = "Dashboard de Voos no Brasil"

    airline_options = [{"label": x, "value": x} for x in sorted(df["airline"].dropna().astype(str).unique())[:100]]
    airport_options = [{"label": x, "value": x} for x in sorted(df["origin_icao"].dropna().astype(str).unique())[:100]]
    default_start = str(df["dt_sched"].min().date()) if "dt_sched" in df.columns and df["dt_sched"].notna().any() else None
    default_end = str(df["dt_sched"].max().date()) if "dt_sched" in df.columns and df["dt_sched"].notna().any() else None

    app.layout = build_layout(default_start, default_end, airline_options, airport_options)
    register_callbacks(app, df)
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
