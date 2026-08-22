<div align="center">
  <img src="./assets/icon.png" alt="ForecastOps Logo" width="120" height="120" />

  <h1>ForecastOps</h1>

  <p><strong>Forecast operacional com incerteza — baselines, backtest temporal, fan charts e what-ifs de estoque.</strong></p>
  <p><strong>Operational forecasting with uncertainty — baselines, temporal backtesting, fan charts and inventory what-ifs.</strong></p>

  <p>
    <a href="#pt-br">PT-BR</a> ·
    <a href="#en">English</a> ·
    <a href="#live-demo">Live Demo</a> ·
    <a href="#stack--tecnologias">Stack</a> ·
    <a href="#arquitetura--architecture">Architecture</a> ·
    <a href="#quick-start--início-rápido">Quick Start</a> ·
    <a href="#autor--author">Author</a>
  </p>

  <p>
    <a href="https://barujafe1.github.io/ForecastOps/"><img alt="Live Demo" src="https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-181717?style=for-the-badge&logo=github&logoColor=white" /></a>
    <img alt="Next.js" src="https://img.shields.io/badge/Next.js-15-000000?style=for-the-badge&logo=nextdotjs" />
    <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-React-3178C6?style=for-the-badge&logo=typescript&logoColor=white" />
    <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
    <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
    <img alt="Lab Demo" src="https://img.shields.io/badge/Status-Lab%20demo-2563EB?style=for-the-badge" />
    <img alt="MIT" src="https://img.shields.io/badge/License-MIT-111827?style=for-the-badge" />
  </p>

  <p>
    <a href="https://barujafe1.github.io/ForecastOps/"><strong>Live Demo</strong></a> ·
    <a href="https://github.com/BarujaFe1/ForecastOps"><strong>Repositório</strong></a> ·
    <a href="https://barujafe.vercel.app/"><strong>Portfólio</strong></a> ·
    <a href="https://www.linkedin.com/in/barujafe/"><strong>LinkedIn</strong></a>
  </p>
</div>

<p align="center">
  <img src="./assets/hero-cover.png" alt="ForecastOps overview" width="100%" />
</p>

---

<a id="pt-br"></a>

## PT-BR

## Visão geral

**ForecastOps** é um MVP lab de previsão operacional com incerteza: baselines, backtesting temporal, fan charts e what-ifs de inventário sobre dados sintéticos.

> **Aviso de lab:** demo de portfólio com dados sintéticos/amostra. Não é produto em produção com SLA, integrações reais de clientes ou garantia operacional.

---

## Problema

Previsões pontuais sem incerteza induzem falsa precisão. Operações precisam de fan charts e backtest, não só um número mágico.

---

## Para quem

- Analistas de demand planning
- Ops de estoque e supply leve
- Portfólio de forecasting aplicado

---

## Funcionalidades

- Baselines de forecast
- Backtesting temporal
- Fan charts de incerteza
- What-ifs de inventário
- **Decision Engine** — ranking dual por acurácia e por custo operacional
- Export estático para GitHub Pages

---

## Decision Engine — o modelo "melhor" pode ser o mais caro

A mesma série é avaliada duas vezes: por acurácia estatística (RMSE/MAE/MASE)
e pelo custo operacional que as decisões induzidas geram — stockout, holding e
waste sob uma política explícita (`data/policies/default.yml`).

**Counterexample dourado** (fixture sintética determinística, travada por teste):

| Modelo | RMSE | Custo operacional/fold |
|---|---|---|
| seasonal_naive | **7.58 (melhor)** | **774.9 (pior)** |
| naive | 22.88 | 615.2 (melhor) |

O vencedor de RMSE planeja buffers enxutos que estouram nos picos promocionais
($8/unidade de stockout vs $0.35/unit·dia de holding). Reduzir o custo de
stockout para ≤ $4 inverte o vencedor — comprove no slider da demo.

![Decision Engine dual ranking](./assets/screenshots/09-decision-dual-ranking.png)

Método completo: [`docs/DECISION_FORECASTING_METHOD.md`](./docs/DECISION_FORECASTING_METHOD.md).

---

## Escopo e limites

- **É:** lab de forecasting operacional em dados sintéticos.
- **Não é:** previsão financeira de produção, trading, AutoML forecasting enterprise.

---

<a id="en"></a>

## English

## Overview

**ForecastOps** is an operational forecasting MVP lab with uncertainty: baselines, temporal backtesting, fan charts and inventory what-ifs on synthetic data.

> **Lab notice:** portfolio demo with synthetic/sample data. Not a production product with SLA, real customer integrations, or operational guarantees.

---

## Problem

Point forecasts without uncertainty create false precision. Operations need fan charts and backtests, not a magic number.

---

## Who it is for

- Demand-planning analysts
- Light inventory/supply ops
- Applied forecasting portfolio reviewers

---

## Features

- Forecast baselines
- Temporal backtesting
- Uncertainty fan charts
- Inventory what-ifs
- **Decision Engine** — dual ranking by accuracy vs operational cost (see PT-BR section; test-locked counterexample: best-RMSE model is the most expensive to run)
- Static export for GitHub Pages

---

## Scope and limits

- **Is:** operational forecasting lab on synthetic data.
- **Is not:** production financial forecasting, trading, enterprise AutoML forecasting.

---

<a id="live-demo"></a>

## Live Demo

**URL:** [https://barujafe1.github.io/ForecastOps/](https://barujafe1.github.io/ForecastOps/)

Demo hospedada para avaliação de portfólio / Hosted for portfolio review.

> Lab demo — synthetic / sample data unless noted. Not a production SLA product.

---

<a id="stack--tecnologias"></a>

## Stack / Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| Next.js 15 / React 19 / TypeScript | UI (incl. build:gh-pages) |
| Recharts / Lucide | Fan charts e UI |
| FastAPI / Pandas / NumPy / SciPy | Modelos e API |
| Pytest / Ruff | Qualidade |

---

<a id="arquitetura--architecture"></a>

## Arquitetura / Architecture

Monorepo com API FastAPI, web Next (export estático para Pages) e pi/index.py para wiring futuro.

`	xt
ForecastOps/
├── api/index.py
├── apps/
│   ├── api/
│   └── web/
├── assets/
├── data/seed/
├── docs/methodology.md
├── scripts/
├── start.bat
└── vercel.json
`

---

<a id="quick-start--início-rápido"></a>

## Quick Start / Início rápido

### Pré-requisitos / Requirements

- Node.js 20+
- Python 3.12+
- npm

### Clonar / Clone

`ash
git clone https://github.com/BarujaFe1/ForecastOps.git
cd ForecastOps
`

### Windows (atalho)

`at
start.bat
`

Sobe API em :8000 e web em :3000.

### Manual

`ash
# API
cd apps/api
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
`

`ash
# Web (outro terminal)
cd apps/web
npm install
npm run dev
`

Abra http://localhost:3000

Copie .env.example se precisar de NEXT_PUBLIC_API_URL.

Para Pages: cd apps/web && npm run build:gh-pages.


---

## Technical decisions / Decisões técnicas

- **Incerteza explícita** (fan charts) como requisito de produto.
- **GitHub Pages** para demo estática estável.
- **Backtest temporal** para evitar overfit de narrativa.

---

## Roadmap

### Implementado
- Baselines, backtest, fan charts, what-ifs, Pages demo
- Decision Engine: ranking dual, sensibilidade de custos, counterexample dourado testado (52 testes, G1–G6)

### Planejado
- Mais baselines
- Ligação opcional API em Vercel
- Cenários multi-SKU

---

<a id="autor--author"></a>

## Autor / Author

Developed by **Felipe Alirio Baruja**.

- **Portfolio:** [https://barujafe.vercel.app/](https://barujafe.vercel.app/)
- **GitHub:** [github.com/BarujaFe1](https://github.com/BarujaFe1)
- **LinkedIn:** [linkedin.com/in/barujafe](https://www.linkedin.com/in/barujafe/)
- **Repository:** [github.com/BarujaFe1/ForecastOps](https://github.com/BarujaFe1/ForecastOps)

---

## License / Licença

MIT License.

See [LICENSE](./LICENSE) for details.

---

<div align="center">
  <p><strong>ForecastOps</strong></p>
  <p>Previsão operacional com incerteza explícita.</p>
  <p><em>Operational forecasts with explicit uncertainty.</em></p>
</div>
