from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def pick_column(df: pd.DataFrame, options: list[str]) -> str | None:
    lower_map = {col.lower(): col for col in df.columns}
    for option in options:
        if option.lower() in lower_map:
            return lower_map[option.lower()]
    for col in df.columns:
        col_low = col.lower()
        if any(option.lower() in col_low for option in options):
            return col
    return None


def normalize_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()
    return df


def load_raw_data(anac_csv: Path, airports_csv: Path, weather_csv: Path | None) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    flights = pd.read_csv(anac_csv, low_memory=False)
    airports = pd.read_csv(airports_csv, low_memory=False)
    weather = pd.read_csv(weather_csv, low_memory=False) if weather_csv and weather_csv.exists() else pd.DataFrame()
    return flights, airports, weather


def clean_and_transform(flights: pd.DataFrame) -> pd.DataFrame:
    flights = normalize_text_columns(flights)
    flights = flights.drop_duplicates().copy()

    dt_real = pick_column(flights, ["PartidaReal", "HoraPartidaReal", "dt_partida_real"])
    dt_sched = pick_column(flights, ["PartidaPrevista", "HoraPartidaPrevista", "dt_partida_prevista"])
    cancel_col = pick_column(flights, ["SituacaoVoo", "StatusVoo", "Cancelado"])
    origin_col = pick_column(flights, ["ICAOAerodromoOrigem", "SiglaICAOOrigem", "Origem"])
    dest_col = pick_column(flights, ["ICAOAerodromoDestino", "SiglaICAODestino", "Destino"])
    company_col = pick_column(flights, ["ICAOEmpresaAerea", "EmpresaAerea", "Companhia"])

    if dt_real:
        flights["dt_real"] = pd.to_datetime(flights[dt_real], errors="coerce")
    else:
        flights["dt_real"] = pd.NaT
    if dt_sched:
        flights["dt_sched"] = pd.to_datetime(flights[dt_sched], errors="coerce")
    else:
        flights["dt_sched"] = pd.NaT

    flights["flight_date"] = flights["dt_sched"].dt.date.astype("string")
    flights["delay_minutes"] = (flights["dt_real"] - flights["dt_sched"]).dt.total_seconds() / 60.0
    flights["delay_minutes"] = flights["delay_minutes"].replace([np.inf, -np.inf], np.nan)
    flights["delay_minutes"] = flights["delay_minutes"].clip(lower=-120, upper=1500)
    flights["is_delayed"] = flights["delay_minutes"] > 15
    flights["is_severe_delay"] = flights["delay_minutes"] > 60

    if cancel_col:
        raw_cancel = flights[cancel_col].astype(str).str.lower()
        flights["is_cancelled"] = raw_cancel.str.contains("cancel") | raw_cancel.isin({"1", "true", "sim"})
    else:
        flights["is_cancelled"] = False

    flights["origin_icao"] = flights[origin_col].str.upper() if origin_col else pd.NA
    flights["dest_icao"] = flights[dest_col].str.upper() if dest_col else pd.NA
    flights["airline"] = flights[company_col].str.upper() if company_col else "NA"

    flights["month"] = flights["dt_sched"].dt.to_period("M").astype("string")
    flights["hour"] = flights["dt_sched"].dt.hour
    flights["day_of_week"] = flights["dt_sched"].dt.day_name()
    flights["time_band"] = pd.cut(
        flights["hour"],
        bins=[-1, 5, 11, 17, 23],
        labels=["Madrugada", "Manha", "Tarde", "Noite"],
    )

    return flights


def enrich_with_airports(flights: pd.DataFrame, airports: pd.DataFrame) -> pd.DataFrame:
    airports = normalize_text_columns(airports)
    icao_col = pick_column(airports, ["icao"])
    city_col = pick_column(airports, ["city", "municipio"])
    country_col = pick_column(airports, ["country", "pais"])
    lat_col = pick_column(airports, ["latitude", "lat"])
    lon_col = pick_column(airports, ["longitude", "lon"])

    required = [icao_col, city_col, country_col, lat_col, lon_col]
    if any(col is None for col in required):
        return flights

    ref = airports[[icao_col, city_col, country_col, lat_col, lon_col]].copy()
    ref.columns = ["icao", "city", "country", "latitude", "longitude"]
    ref["icao"] = ref["icao"].str.upper()
    ref = ref.drop_duplicates(subset=["icao"])

    flights = flights.merge(ref.add_prefix("origin_"), how="left", left_on="origin_icao", right_on="origin_icao")
    flights = flights.merge(ref.add_prefix("dest_"), how="left", left_on="dest_icao", right_on="dest_icao")
    return flights


def enrich_with_weather(flights: pd.DataFrame, weather: pd.DataFrame) -> pd.DataFrame:
    if weather.empty:
        return flights
    weather = normalize_text_columns(weather)
    icao_col = pick_column(weather, ["icao"])
    date_col = pick_column(weather, ["date", "data"])
    t_col = pick_column(weather, ["temperature_mean_c"])
    p_col = pick_column(weather, ["precipitation_mm"])
    w_col = pick_column(weather, ["wind_speed_max_kmh"])
    if not icao_col or not date_col:
        return flights

    keep = [col for col in [icao_col, date_col, t_col, p_col, w_col] if col is not None]
    weather = weather[keep].copy()
    rename_map = {icao_col: "origin_icao", date_col: "flight_date"}
    if t_col:
        rename_map[t_col] = "wx_temperature_mean_c"
    if p_col:
        rename_map[p_col] = "wx_precipitation_mm"
    if w_col:
        rename_map[w_col] = "wx_wind_max_kmh"
    weather = weather.rename(columns=rename_map)
    weather["origin_icao"] = weather["origin_icao"].str.upper()
    weather["flight_date"] = pd.to_datetime(weather["flight_date"], errors="coerce").dt.date.astype("string")
    weather = weather.drop_duplicates(subset=["origin_icao", "flight_date"])

    return flights.merge(weather, how="left", on=["origin_icao", "flight_date"])


def build_aggregations(flights: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        flights.groupby(["month", "airline"], dropna=False)
        .agg(
            total_flights=("airline", "size"),
            cancelled_rate=("is_cancelled", "mean"),
            delay_rate=("is_delayed", "mean"),
            severe_delay_rate=("is_severe_delay", "mean"),
            avg_delay_minutes=("delay_minutes", "mean"),
        )
        .reset_index()
    )
    return grouped


def run_pipeline(anac_csv: Path, airports_csv: Path, weather_csv: Path | None, out_dir: Path) -> tuple[Path, Path]:
    flights, airports, weather = load_raw_data(anac_csv, airports_csv, weather_csv)
    flights = clean_and_transform(flights)
    flights = enrich_with_airports(flights, airports)
    flights = enrich_with_weather(flights, weather)

    out_dir.mkdir(parents=True, exist_ok=True)
    fact_path = out_dir / "flights_integrated.parquet"
    agg_path = out_dir / "flights_monthly_airline.csv"
    flights.to_parquet(fact_path, index=False)
    build_aggregations(flights).to_csv(agg_path, index=False)
    return fact_path, agg_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline de integração, limpeza e transformação.")
    parser.add_argument("--anac-csv", default="data/raw/anac/anac_voos_raw.csv")
    parser.add_argument("--airports-csv", default="data/raw/airports/airports_reference.csv")
    parser.add_argument("--weather-csv", default="data/raw/weather/weather_daily.csv")
    parser.add_argument("--out-dir", default="data/processed")
    args = parser.parse_args()

    weather_path = Path(args.weather_csv)
    fact, agg = run_pipeline(
        anac_csv=Path(args.anac_csv),
        airports_csv=Path(args.airports_csv),
        weather_csv=weather_path if weather_path.exists() else None,
        out_dir=Path(args.out_dir),
    )
    print(f"Pipeline concluído. Saídas: {fact} | {agg}")


if __name__ == "__main__":
    main()
