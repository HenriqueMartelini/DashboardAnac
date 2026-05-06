from __future__ import annotations

import argparse
from pathlib import Path

from src.analysis.eda_insights import write_markdown_report, generate_insights
from src.data_collection.collect_anac_data import collect_airports_reference, collect_anac_dataset
from src.data_collection.collect_weather_api import collect_weather
from src.data_processing.integrate_clean_transform import run_pipeline
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description="Orquestra pipeline completo do projeto final.")
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--processed-dir", default="data/processed")
    parser.add_argument("--start-date", default="2022-01-01")
    parser.add_argument("--end-date", default="2023-12-31")
    parser.add_argument("--max-airports-weather", type=int, default=50)
    parser.add_argument("--force-fallback-anac", action="store_true")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    processed_dir = Path(args.processed_dir)
    anac_csv = collect_anac_dataset(raw_dir, force_fallback=args.force_fallback_anac)
    airports_csv = collect_airports_reference(raw_dir)
    weather_csv = collect_weather(
        airports_csv=airports_csv,
        output_csv=raw_dir / "weather" / "weather_daily.csv",
        start_date=args.start_date,
        end_date=args.end_date,
        max_airports=args.max_airports_weather,
    )

    fact_path, _ = run_pipeline(
        anac_csv=anac_csv,
        airports_csv=airports_csv,
        weather_csv=weather_csv,
        out_dir=processed_dir,
    )

    df = pd.read_parquet(fact_path)
    insights = generate_insights(df)
    write_markdown_report(insights, Path("reports/insights.md"))
    print("Pipeline completo finalizado com sucesso.")


if __name__ == "__main__":
    main()
