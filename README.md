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

## Read-only product MCP server

Start the stdio MCP server directly:

```powershell
python mcp_server/server.py
```

Discover available tools and verify the read-only MCP client:

```powershell
python mcp_server/client.py
python -m pytest tests/test_product_mcp.py -q
```

Phase 2 exposes only catalog read operations: product search, product
details, stock status, price lookup and category listing. It does not
modify carts or orders.

## Cart command mode

Open the AI Assistant and enable **Cart command mode** to use explicit commands:

- `Neem Soap`
- `Add 2 Rose Soaps`
- `Update Rose Soap quantity to 3`
- `Remove Neem Soap`
- `Show my cart`

## Customer support

Use the **Support** button in the storefront to create a ticket and review its
email draft. Sending requires clicking **Approve & Send Email**. Configure
`SUPPORT_RECIPIENT` to show a destination; without it, the ticket is saved but
email sending is unavailable. The current transport only supports a mock mode
(`GMAIL_TRANSPORT=mock`) or reports that email was not sent; mock submission
does not deliver a real email. A submitted status does not confirm delivery.

## Database and generated files

Commit database models, Alembic migrations, and safe seed scripts—not database credentials, live database dumps, or user/session data. Cart spreadsheets are generated at runtime and are excluded from Git.

## Project overview

- **Storefront:** browse products, manage a session cart, place orders, and view order history.
- **AI assistant:** routes each question to one of four specialized agents; uses hybrid knowledge retrieval and relevant business tools.
- **Knowledge retrieval:** combines keyword and vector search, then rank fusion, to provide relevant context and sources.
- **Workflow visibility:** streams agent workflow events to the UI.
- **Current scope:** a buildathon MVP; payment processing and production deployment are not included.
