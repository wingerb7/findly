## Findly – AI-Powered Shopify Search

Een product- en conversatiegestuurde AI-zoekmachine voor Shopify-winkels. Findly combineert tekst- en beeld‑embeddings, vector search (pgvector) en conversatie‑refinements om betere productresultaten te leveren over meerdere winkels.

### Inhoud
- Overzicht en architectuur
- Snelstart (lokale setup en Docker)
- Configuratie (.env)
- Mappenstructuur
- Belangrijkste workflows
- API-overzicht
- Ontwikkelworkflow, testen en kwaliteit
- Monitoring en performance
- Security & privacy

---

## Overzicht en architectuur

- FastAPI-app met modulair services- en features‑ontwerp.
- PostgreSQL + pgvector voor semantische vector search; Redis voor caching.
- Embeddings (tekst + beeld) voor producten; optioneel gecombineerde embedding.
- Conversational refinements (follow‑ups, filtervoorstellen), adaptive filters, knowledge base en transfer learning.

Hoofdonderdelen:
- API: `ai_shopify_search/api/*`
- Orchestratie: `ai_shopify_search/services/search_orchestrator.py`
- Vectorzoeklogica: `ai_shopify_search/core/vector_search_utils.py`
- Shopify‑import: `ai_shopify_search/services/Shopify import/*` + `api/products/products_import_router.py`
- Refinements: `ai_shopify_search/features/refinement/*`

---

## Snelstart

### Vereisten
- Python 3.11+
- PostgreSQL 15+ met pgvector-extensie (Docker Compose start dit automatisch)
- Redis 7+

### Lokale setup (zonder Docker)
1) Installeer dependencies
```bash
make install
```
2) Start PostgreSQL en Redis (lokaal of via Docker Compose)
```bash
docker compose up -d postgres redis
```
3) Zet je `.env` in `ai_shopify_search/.env` (zie configuratie hieronder)
4) Database migreren (optioneel als Alembic gebruikt wordt):
```bash
make migrate
```
5) Start de server
```bash
cd ai_shopify_search
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
Docs: `http://localhost:8000/docs` – Health: `http://localhost:8000/health`

### Docker (volledige stack)
```bash
docker compose up -d
```
Services: Postgres (5432), Redis (6379), API (8000), Locust (8089), Prometheus (9090), Grafana (3000)

---

## Configuratie (.env)
Plaats `.env` in `ai_shopify_search/.env` (zie `ai_shopify_search/core/config.py`). Belangrijkste variabelen:

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/findly
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# OpenAI (embeddings; en optioneel beeld)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=text-embedding-ada-002

# Shopify
SHOPIFY_STORE_URL=https://<your-store>.myshopify.com
SHOPIFY_TOKEN=<admin-access-token>

# Sentry (optioneel)
SENTRY_DSN=
SENTRY_ENVIRONMENT=development
SENTRY_TRACES_SAMPLE_RATE=0.1

# Overig
DEBUG=true
LOG_LEVEL=INFO
```

Embedding-gewichten per categorie (standaard aanwezig – aanpasbaar via ENV): zie `EMBEDDING_WEIGHTS` in `ai_shopify_search/core/config.py`.

---

## Mappenstructuur

```
Findly/
├─ ai_shopify_search/
│  ├─ api/                       # FastAPI routers (products, conversational, ai-learning, benchmark, feedback)
│  │  ├─ products/               # Product import/search/utility subrouters
│  │  └─ ...
│  ├─ core/                      # Core: config, database, models, embeddings, vector search utils
│  ├─ features/                  # AI features: refinements, adaptive filters, knowledge base, price intent, ...
│  │  ├─ refinement/             # Conversational refinements (behavior/context/templates/generators)
│  │  ├─ adaptive_filters/
│  │  ├─ knowledge_base/
│  │  ├─ price_intent/
│  │  └─ benchmark/              # (optioneel; endpoints gemarkeerd als not_implemented)
│  ├─ services/                  # Service‑laag & orchestrators
│  │  ├─ Shopify import/         # Shopify API client, parser, import orchestrator, metrics
│  │  └─ ...
│  ├─ utils/                     # Validatie, privacy, sanitization, fuzzy search, embedding utils
│  ├─ tests/                     # Unit, integration, performance tests (+ conftest)
│  ├─ main.py                    # FastAPI app entrypoint (mount routers, /docs, /health)
│  └─ ...
├─ demo/                         # Conversational demo UI (optioneel, mount op /demo)
├─ static/                       # Demo assets (optioneel)
├─ Dockerfile                    # API container
├─ docker-compose.yml            # Volledige stack (Postgres, Redis, API, Locust, Prometheus, Grafana)
├─ Makefile                      # Dev/CI-hulptaken (install, test, lint, migrate, dev, etc.)
└─ start_fast.py                 # Snelle start voor minimale testomgeving
```

---

## Belangrijkste workflows

### 1) Shopify import → database → embeddings
1. Endpoint(s): `GET /api/products/import/*`
2. Orchestratie: `services/Shopify import/shopify_import_orchestrator.py`
3. Product parsing + verrijking → `core/embeddings.py` genereert tekst/beeld/combined embeddings
4. Opslag in Postgres (models: `core/models.py`), inclusief `combined_embedding_vector`

### 2) Zoeken (vector + filters + fallback)
1. Endpoint(s): `GET /api/products/search`, `GET /api/products/search-get`
2. Orchestratie: `services/search_orchestrator.py`
3. Vectorzoekopdracht: `core/vector_search_utils.py` (pgvector cosine distance)
4. Filters (prijs, vendor, type) + fuzzy fallback
5. Resultaatopbouw + analytics

### 3) Conversational refinements
1. Endpoints: `POST /conversational/search`, `POST /conversational/refine` (zie `api/conversational_router.py`)
2. Context- en gedrag-analyse: `features/refinement/*` (o.a. `refinement_behavior.py`)
3. Generatoren produceren vervolgvragen/filtersuggesties

### 4) Adaptive filters, knowledge base en transfer learning
- Adaptive filters: `features/adaptive_filters/*` optimaliseren filtering op basis van prestaties.
- Knowledge base: `features/knowledge_base/*` voor patronen en winkelprofielen.
- Transfer learning: aanbevelingen tussen winkels. API: `POST /api/ai-learning/*`.

---

## API-overzicht (selectie)

- Products
  - `GET /api/products/search` (of `search-get`) – semantisch zoeken (query, store_id, prijs, similarity_threshold)
  - `GET /api/products/import/test-connection|count-products|import-products` – Shopify
  - `GET /api/products/get-product-details` – detailinformatie direct uit Shopify

- Conversational
  - `POST /conversational/search` – conversatiegestuurd zoeken
  - `POST /conversational/refine` – refinements doorvoeren op bestaande sessie

- AI Learning
  - `POST /api/ai-learning/knowledge-base/*`
  - `POST /api/ai-learning/pattern-learning/*`
  - `POST /api/ai-learning/transfer-learning/*`

- Benchmark (optioneel; niet geïmplementeerd)
  - `GET /api/benchmark/health|metrics`

- Overig
  - `GET /docs`, `GET /health`, `GET /` (welkomstboodschap)

---

## Ontwikkelworkflow, testen en kwaliteit

### NPM/Make commando’s (selectie)
```bash
make install           # Dependencies installeren
make dev               # Dev server starten (uvicorn)
make migrate           # Alembic migrations
make test              # Alle tests
make test-smoke        # Alleen smoke tests (snel)
make test-cov          # Tests met coverage rapport
make lint format       # Lint en format
make type-check        # Mypy
make reembed ARGS="--store-id demo --batch-size 100"  # Backfill embeddings (te3-small)
```

### Embeddings backfill (te3-small)
- On-the-fly: nieuwe/ontbrekende vectors worden tijdens import automatisch gezet.
- Batch backfill:
  ```bash
  make reembed ARGS="--store-id demo --batch-size 100"
  # of
  cd ai_shopify_search
  PYTHONPATH="$(pwd)/..:$PYTHONPATH" python3 ../scripts/reembed_products.py --store-id demo --batch-size 100
  ```

### Testen
- Unit-, integratie- en performancetests: `ai_shopify_search/tests/*`
- Coverage‑drempel: 80% (CI‑check aanbevolen)

### CI/CD (aanbevolen)
- Smoke tests als eerste gate (GitHub Actions workflow `smoke.yml`).
- Daarna unit + coverage in `ci.yml` met drempel ≥ 80%.
- Linting (PEP8), type‑checks, complexity checks.
- Zorg dat de pipeline nooit rood blijft na een commit.

---

## Monitoring en performance

- Prometheus + Grafana via `docker-compose.yml` (optioneel)
- Loadtesting met Locust: `make load-test` of UI op `http://localhost:8089` (Docker‑service `locust`).

---

## Security & privacy

- Geen secrets committen. Gebruik `.env` en secret managers.
- Anonimiseer PII in logs (zie `utils/privacy/privacy_utils.py`).
- Sentry optioneel; let op PII‑instellingen.

---

## Demo

- Conversational demo UI: `demo/conversational_demo.html`. In `main.py` wordt `/demo` automatisch gemount als de map bestaat.
- Demo‑assets in `static/`.

---

## Troubleshooting

- Postgres of Redis niet bereikbaar? Controleer Docker‑containers en `DATABASE_URL`/`REDIS_*` in `.env`.
- Embeddings werken niet? Controleer `OPENAI_API_KEY` en internettoegang.
- pgvector extensie: wordt automatisch geënabled bij start (`main.py`), mits Postgres gebruikt wordt.

---

## Licentie
Zie `LICENSE`.


