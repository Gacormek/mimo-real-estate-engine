# MiMo Real Estate Intelligence Engine

AI-powered real estate analysis platform built on the MiMo LLM with a multi-agent architecture.

## Architecture

```
+------------------------------------------------------------------+
|                     MiMo Real Estate Engine                       |
|                                                                   |
|  +------------------------------------------------------------+   |
|  |                     Agent Kernel                             |   |
|  |  +----------+  +----------+  +----------+  +----------+    |   |
|  |  | register |  | execute  |  | status   |  | event    |    |   |
|  |  | _agent   |  | _pipeline|  |          |  | _bus     |    |   |
|  |  +----------+  +----------+  +----------+  +----------+    |   |
|  +------------------------------------------------------------+   |
|         |            |              |              |              |
|  +------+------+-----+------+------+-----+------+-----+        |
|  |      |      |     |      |      |     |      |     |        |
|  v      v      v     v      v      v     v      v     v        |
| +----+ +----+ +----+ +----+ +----+ +----+ +----+               |
| |Scou| |Valu| |Risk| |Nego| |Mort| |Leal| |Port|               |
| |t   | |tion| |    | |tia-| |gag | |    | |fol-|               |
| |    | |    | |    | |tion| |e   | |    | |io  |               |
| +----+ +----+ +----+ +----+ +----+ +----+ +----+               |
|    |      |      |      |      |      |      |                  |
|    v      v      v      v      v      v      v                  |
| +------------------------------------------------------------+   |
|  |                    FastAPI REST Layer                       |   |
|  +------------------------------------------------------------+   |
|         |                                                         |
|         v                                                         |
|  +------------------+                                            |
|  |  Web Dashboard   |                                            |
|  +------------------+                                            |
+------------------------------------------------------------------+
```

## File Structure

```
mimo-real-estate-engine/
|-- README.md
|-- requirements.txt
|-- Dockerfile
|-- docker-compose.yml
|-- .github/
|   `-- workflows/
|       `-- ci.yml
|-- config/
|   `-- settings.py
|-- app/
|   |-- main.py
|   |-- kernel/
|   |   `-- agent_kernel.py
|   |-- agents/
|   |   |-- property_scout.py
|   |   |-- valuation_agent.py
|   |   |-- risk_agent.py
|   |   |-- negotiation_agent.py
|   |   |-- mortgage_agent.py
|   |   |-- legal_agent.py
|   |   `-- portfolio_agent.py
|   `-- routers/
|       `-- real_estate.py
`-- dashboard/
    `-- index.html
```

## Tech Stack

- **FastAPI** -- Async Python web framework
- **Python 3.11+** -- Runtime
- **MiMo LLM** -- Nous Research language model for intelligent analysis
- **Docker** -- Containerization and deployment
- **Pydantic** -- Settings management and data validation
- **Uvicorn** -- ASGI server

## Agents

| Agent | Description |
|---|---|
| **PropertyScout** | Discovers listings, tracks price history, analyzes neighborhood data |
| **Valuation** | Comparable sales analysis, rental yield calculation, appreciation forecasting |
| **Risk** | Flood zone assessment, crime statistics, school district ratings, zoning review |
| **Negotiation** | Generates offer strategies and counter-offer recommendations |
| **Mortgage** | Rate comparison across lenders, approval probability scoring, payment calculation |
| **Legal** | Contract review, title search, lien detection |
| **Portfolio** | Holdings overview, cash flow analysis, ROI calculation |

## API Endpoints

- `GET /` -- Root info
- `GET /health` -- Health check
- `GET /api/v1/status` -- Kernel and agent status
- `POST /api/v1/scout` -- PropertyScout analysis
- `POST /api/v1/valuation` -- Valuation analysis
- `POST /api/v1/risk` -- Risk assessment
- `POST /api/v1/negotiation` -- Negotiation strategy
- `POST /api/v1/mortgage` -- Mortgage analysis
- `POST /api/v1/legal` -- Legal review
- `POST /api/v1/portfolio` -- Portfolio analysis
- `POST /api/v1/pipeline` -- Execute full agent pipeline

## How to Run

### Local

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000` and the dashboard at `http://localhost:8000/dashboard`.

## License

MIT
