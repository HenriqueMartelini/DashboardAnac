# Projeto Final Completo - Dashboard Interativo de Voos no Brasil

Projeto de Ciência de Dados com Python + Dash para analisar voos no Brasil (ANAC), com pipeline completo:

- aquisicao automatizada de dados
- integracao de fontes
- limpeza e transformacao
- analise exploratoria com insights
- dois dashboards interativos
- bonus de coleta automatica de clima via API

## 1) Requisitos atendidos

- Dataset com mais de 10.000 registros (ANAC)
- Minimo de 2 arquivos distintos (ANAC + aeroportos; com clima como 3a fonte)
- Pipeline completo de Ciencia de Dados
- Dois dashboards:
  - Dashboard 1: visao geral executiva
  - Dashboard 2: exploracao interativa (>=5 visualizacoes e >=2 filtros)
- Bonus: crawler e coleta automatica de dados por API

## 2) Estrutura do projeto

`src/data_collection/collect_anac_data.py` -> coleta dados de voos ANAC e base de aeroportos  
`src/data_collection/crawler_anac_portal.py` -> crawler robusto do portal ANAC  
`src/data_collection/collect_weather_api.py` -> coleta automatica de clima (Open-Meteo)  
`src/data_processing/integrate_clean_transform.py` -> limpeza, integracao e transformacao  
`src/analysis/eda_insights.py` -> geracao de insights descritivos  
`src/dashboard/app.py` -> app Dash  
`src/dashboard/layouts.py` -> layout dos dashboards  
`src/dashboard/callbacks.py` -> callbacks e visualizacoes interativas  
`src/run_pipeline.py` -> orquestrador completo ponta a ponta

## 3) Instalacao

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 4) Execucao do pipeline completo

```bash
python -m src.run_pipeline --start-date 2022-01-01 --end-date 2023-12-31 --max-airports-weather 50
```

Opcional (ambiente offline/demonstração rápida):

```bash
python -m src.run_pipeline --force-fallback-anac --start-date 2023-01-01 --end-date 2023-03-31 --max-airports-weather 8
```

Saidas esperadas:

- `data/raw/anac/anac_voos_raw.csv`
- `data/raw/airports/airports_reference.csv`
- `data/raw/weather/weather_daily.csv`
- `data/processed/flights_integrated.parquet`
- `data/processed/flights_monthly_airline.csv`
- `reports/insights.md`

## 5) Executar somente o crawler ANAC (bonus)

```bash
python -m src.data_collection.crawler_anac_portal --workers 6 --limit 10
```

## 6) Rodar dashboard interativo

```bash
python -m src.dashboard.app
```

Abra no navegador o endereco exibido (tipicamente http://127.0.0.1:8050/).

## 7) Storytelling e foco analitico

O dashboard foi desenhado para comunicar insights e nao apenas mostrar graficos:

- painal executivo com indicadores-chave
- exploracao de causas por hora, companhia, rota, aeroporto e clima
- comparacoes relevantes para apoiar tomada de decisao operacional
