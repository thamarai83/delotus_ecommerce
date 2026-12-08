# De Lotus Cosmetics

An AI-assisted cosmetics e-commerce application with a NiceGUI storefront, FastAPI services, intent-routed CrewAI agents, PostgreSQL persistence, and hybrid RAG.

## Requirements

- Python
- PostgreSQL
- An OpenAI API key for AI and embedding features

## Setup (Windows PowerShell)

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your local PostgreSQL connection string, OpenAI API key, and unique values for `INTERNAL_API_KEY` and `STORAGE_SECRET`. Never commit `.env`.

Create the database, apply migrations, and load safe sample products:

```powershell
python -m alembic upgrade head
python -m database.seed
```

## Run the application

Start the API in one terminal:

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001
```

Start the storefront in another terminal:

```powershell
python frontend/app.py
```

Open <http://127.0.0.1:8080>.

## Database and generated files

Commit database models, Alembic migrations, and safe seed scripts—not database credentials, live database dumps, or user/session data. Cart spreadsheets are generated at runtime and are excluded from Git.

## Project overview

- **Storefront:** browse products, manage a session cart, place orders, and view order history.
- **AI assistant:** routes each question to one of four specialized agents; uses hybrid knowledge retrieval and relevant business tools.
- **Knowledge retrieval:** combines keyword and vector search, then rank fusion, to provide relevant context and sources.
- **Workflow visibility:** streams agent workflow events to the UI.
- **Current scope:** a buildathon MVP; payment processing and production deployment are not included.
