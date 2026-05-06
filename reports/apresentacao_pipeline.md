# Apresentacao Breve do Pipeline - Projeto Final

## Tema
Desempenho da aviacao comercial no Brasil com foco em atrasos, cancelamentos, sazonalidade e efeito de clima.

## Fontes de dados
- ANAC (dados estatisticos de voos)
- Base publica de aeroportos (OpenFlights)
- Open-Meteo API (dados historicos de clima por aeroporto)

## Etapas executadas
1. Aquisicao de dados com Python/Pandas e scripts automaticos
2. Integracao de diferentes arquivos via merge/concatenacao
3. Limpeza e tratamento:
   - valores ausentes
   - duplicatas e inconsistencias
   - padronizacao de tipos e formatos
4. Transformacao:
   - criacao de variaveis (atraso em minutos, atraso grave, faixas de horario)
   - agregacoes por companhia, rota, aeroporto e periodo
5. Analise exploratoria:
   - estatisticas descritivas
   - identificacao de padroes e relacoes

## Principais insights esperados
- Tendencias de atraso ao longo dos meses
- Companhias com maior/menor taxa de cancelamento
- Rotas e aeroportos mais criticos
- Faixas de horario com pior pontualidade
- Relacao entre precipitacao e aumento de atrasos

## Dashboards entregues
### Dashboard 1 - Visao Geral
- KPIs executivos
- graficos sinteticos de atraso/cancelamento
- foco em leitura rapida para decisores

### Dashboard 2 - Exploracao Interativa
- filtros por periodo, companhia e aeroporto
- no minimo 5 visualizacoes de tipos distintos
- comparacoes e analises aprofundadas

## Bonus
Crawler do portal da ANAC e coleta automatica de clima via API.
