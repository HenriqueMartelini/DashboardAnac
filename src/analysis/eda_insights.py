from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def generate_insights(df: pd.DataFrame) -> list[str]:
    insights: list[str] = []
    if df.empty:
        return ["Dataset integrado vazio."]

    total = len(df)
    delay_rate = df["is_delayed"].mean() if "is_delayed" in df.columns else 0
    cancel_rate = df["is_cancelled"].mean() if "is_cancelled" in df.columns else 0
    avg_delay = df["delay_minutes"].mean() if "delay_minutes" in df.columns else 0

    insights.append(f"Foram analisados {total:,} voos no período selecionado.")
    insights.append(f"A taxa de atraso (>15 min) foi de {delay_rate:.2%}, indicando pressão operacional relevante.")
    insights.append(f"A taxa de cancelamento foi de {cancel_rate:.2%}, com impacto direto na experiência do passageiro.")
    insights.append(f"O atraso médio foi de {avg_delay:.1f} minutos.")

    if {"origin_icao", "is_delayed"}.issubset(df.columns):
        critical_airports = (
            df.groupby("origin_icao", dropna=False)["is_delayed"]
            .mean()
            .sort_values(ascending=False)
            .head(5)
        )
        insights.append(
            "Aeroportos mais críticos em taxa de atraso: "
            + ", ".join([f"{idx} ({val:.1%})" for idx, val in critical_airports.items()])
            + "."
        )

    if {"airline", "is_cancelled"}.issubset(df.columns):
        by_airline = (
            df.groupby("airline", dropna=False)["is_cancelled"].mean().sort_values(ascending=False).head(5)
        )
        insights.append(
            "Companhias com maior taxa de cancelamento: "
            + ", ".join([f"{idx} ({val:.1%})" for idx, val in by_airline.items()])
            + "."
        )

    if {"wx_precipitation_mm", "is_delayed"}.issubset(df.columns):
        weather_cut = pd.cut(
            pd.to_numeric(df["wx_precipitation_mm"], errors="coerce"),
            bins=[-0.1, 0.1, 5, 20, 500],
            labels=["Sem chuva", "Chuva fraca", "Chuva moderada", "Chuva forte"],
        )
        wx = (
            df.assign(rain_band=weather_cut)
            .groupby("rain_band", observed=False)["is_delayed"]
            .mean()
            .dropna()
        )
        if not wx.empty:
            insights.append(
                "Relação clima-atraso: "
                + ", ".join([f"{idx} ({val:.1%})" for idx, val in wx.items()])
                + "."
            )

    insights.append(
        "Interpretação: padrões de atraso e cancelamento variam por aeroporto, companhia e condição climática, "
        "sugerindo oportunidades de planejamento sazonal e reforço operacional em nós críticos."
    )
    return insights


def write_markdown_report(insights: list[str], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Insights do Projeto de Voos no Brasil", ""]
    for item in insights:
        lines.append(f"- {item}")
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera insights descritivos a partir do dataset integrado.")
    parser.add_argument("--input", default="data/processed/flights_integrated.parquet")
    parser.add_argument("--output", default="reports/insights.md")
    args = parser.parse_args()

    df = pd.read_parquet(args.input)
    insights = generate_insights(df)
    write_markdown_report(insights, Path(args.output))
    print(f"Relatório de insights salvo em {args.output}")


if __name__ == "__main__":
    main()
