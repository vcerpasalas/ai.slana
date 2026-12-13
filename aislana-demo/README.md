# Ai·slana demo v0.1

Thermal check of one building material against Peru's RNE EM.110.

You choose a material, where it goes (wall, roof or floor), the bioclimatic zone and the thickness.
Aislana calculates R and U, checks U against the EM.110 limit for that zone and shows
every step of the calculation. If the material has no known conductivity, a small
scikit-learn model estimates it from density and category and labels it as an estimate.

![Result screen](docs/screenshot.png)

## Stack

| Layer | Tool |
|---|---|
| Frontend | Angular 22 (standalone components, signals) |
| API | Python 3.13 and FastAPI |
| AI | scikit-learn (λ estimation) |
| Database | PostgreSQL 17 (SQLite fallback for local runs) |
| Packaging | Docker and Docker Compose |
| Cloud | AWS (next step, see below) |

## Run it

### With Docker (recommended)

```bash
docker compose up --build
```

- App: http://localhost:8080
- API docs: http://localhost:8000/docs

### Without Docker

Backend (uses SQLite if `DATABASE_URL` is not set):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Frontend (proxies `/api` to port 8000):

```bash
cd frontend
npm install
npm start
```

Open http://localhost:4200.

### Tests

```bash
cd backend && pytest          # 11 tests: formulas, EM.110 limits, API, AI estimate
cd frontend && npx ng test    # 2 component tests
```

## Languages

The interface is in English and Spanish, with a switch in the top right corner. The choice is saved in the browser. Zone names use the official Spanish names in Spanish and English translations in English (for example, Altoandino and High Andean).

## How the calculation works

Single homogeneous layer, no thermal bridges:

```
R  = d / λ                 (m²K/W)
RT = Rsi + R + Rse         (m²K/W)
U  = 1 / RT                (W/m²K)
EM.110 check: U ≤ U max of the zone and element
```

Values taken from RNE EM.110 ("Confort térmico y lumínico con eficiencia energética"):

| | Rsi | Rse | Source |
|---|---|---|---|
| Wall | 0.06 | 0.11 | Anexo N° 2, numeral 3.1 |
| Roof, zones 4, 5, 6 | 0.09 | 0.05 | Anexo N° 2 (upward heat flow) |
| Roof, other zones | 0.17 | 0.05 | Anexo N° 2 |
| Raised floor, zones 4, 5, 6 | 0.09 | 0.09 | Anexo N° 2, numeral 10 |
| Raised floor, other zones | 0.17 | 0.17 | Anexo N° 2, numeral 10 |

U max per zone comes from Tabla N° 2 (for example, zone 5 High Andean: wall 1.00, roof 0.83, floor 3.26 W/m²K).

Floors are checked as raised floors with open air below, which is the method EM.110 gives in Anexo N° 2. Floors on the ground are not covered. Windows are not covered either, because EM.110 sets no maximum U for them (only air permeability classes).
All of these live in `backend/app/em110.py`, so they are easy to check and update.

The app also returns the minimum thickness that would meet the limit:
`d = λ × (1 / U max − Rsi − Rse)`.

## Where AI is used and where it is not

| Step | AI |
|---|---|
| R, U and the EM.110 check | No. Fixed formulas, shown line by line |
| Missing conductivity (λ) | Yes. Ridge regression on log(density) and category |

The estimator is trained on the material catalog when the API starts. Its error is measured
with leave-one-out cross-validation and shown as a range next to the estimate. With 15
materials the range is wide (around ±40%), so an estimate is a starting point, not a result.

## What is real and what is a placeholder

- **Real:** EM.110 zones, U max limits and surface resistances (verify against the official PDF before using the app on a real project).
- **Placeholder:** material properties in `backend/app/seed.py` are typical reference values (ISO 10456 / CIBSE Guide A range), not lab measurements. Replace them with values from the UCSM research, the EM.110 annexes or lab reports, and write the source in `source_ref`.
- **Not included yet:** ichu, totora and the ichu, sawdust and fiber composite. They need cited lab values before they go into the catalog. Until then you can test them as a "New material" with the AI estimate.

## Database

Tables from the Aislana database plan used in this demo: `users`, `categories`, `materials`,
`climate_zones` and `assessments`.

Changes from the plan:

- `climate_zones` has `u_max_wall_em110`, `u_max_roof_em110` and `u_max_floor_em110` instead of one `u_max_em110`, because EM.110 sets different limits for walls, roofs and floors.

If you ran an earlier version with Docker, reset the database once with `docker compose down -v`.
- `assessments` adds `element`, `material_name`, `conductivity_used` and `conductivity_estimated`, so each result can be traced back to the λ that produced it.

Next iteration: `material_equivalences`, `material_offers` and `suppliers` (compare alternatives, prices and suppliers).

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/api/climate-zones` | EM.110 zones with U max for walls, roofs and floors |
| GET | `/api/categories` | Material categories |
| GET | `/api/materials?q=` | Material catalog, optional search by name |
| POST | `/api/estimate-conductivity` | AI estimate of λ from density and category |
| POST | `/api/assessments` | Runs and saves one assessment |

Example:

```bash
curl -X POST http://localhost:8000/api/assessments \
  -H "Content-Type: application/json" \
  -d '{"material_id": 1, "thickness_mm": 300, "climate_zone_id": 5, "element": "wall"}'
```

## Deploy on Vercel

Three pieces: the database (Neon), the API (Python function) and the frontend (static site).

1. Push this repository to GitHub.
2. **API:** in Vercel, add a new project from the repo with **Root Directory** `backend`. Vercel detects FastAPI and reads the entrypoint from `pyproject.toml`.
3. **Database:** in the API project, open Storage, add **Neon** from the Marketplace and connect it. Vercel adds `DATABASE_URL` to the project. Redeploy. Tables and starting data are created on the first request.
4. Check `https://<your-api>.vercel.app/api/health` and `/api/climate-zones`.
5. **Frontend:** in `frontend/vercel.json`, replace `REPLACE-WITH-YOUR-API` with your API domain. Add a second Vercel project from the same repo with **Root Directory** `frontend`.

The frontend forwards `/api` to the API, so the browser sees one site and no CORS setup is needed.

Without `DATABASE_URL` the API falls back to SQLite, which does not keep data on Vercel. Always connect Neon.

## AWS (later)

Not deployed yet. A simple path that fits this stack:

- Frontend: build with `ng build` and host on S3 with CloudFront.
- Backend: push the backend image to ECR and run it on App Runner or ECS Fargate.
- Database: Amazon RDS for PostgreSQL, with `DATABASE_URL` stored in Secrets Manager.

## Project structure

```
backend/
  app/
    em110.py       EM.110 zones, limits and surface resistances
    thermal.py     R, U, EM.110 check and minimum thickness (no AI)
    estimator.py   scikit-learn λ estimator
    models.py      SQLAlchemy tables
    seed.py        starting data
    main.py        FastAPI routes
  tests/
frontend/
  src/app/         Angular page, API client, English and Spanish text, styles
docker-compose.yml
```
