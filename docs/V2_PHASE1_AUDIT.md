# De Lotus Cosmetics V2 - Phase 1 Audit

## Repository and preservation status

- V1 baseline commit: `2d91ae6 Initial project commit`
- V1 branch: `main`
- V2 branch: `version-2`
- The V2 branch is currently at the same commit as `main`, so V1 behavior remains preserved on `main`.
- Existing uncommitted `.gitignore` changes were not modified or included in V1.
- The De Lotus V2 skill was migrated from `.github/skills.md` to `.github/skills/de-lotus-v2/SKILL.md`.

## Verified V1 architecture

- Frontend: NiceGUI in `frontend/app.py`
- API: FastAPI routers in `backend/main.py` and `backend/`
- Persistence: PostgreSQL through SQLAlchemy and Alembic
- Commerce services: product, cart, order and Excel synchronization
- Session security: signed session IDs and API-key verification
- AI routing: keyword routing with one selected CrewAI agent in `flows/ecommerce_flow.py`
- Agent definitions: Beauty, Cart, Order and Support agents in `agents/ecommerce_agents.py`
- Knowledge retrieval: hybrid BM25, cosine similarity and reciprocal rank fusion in `rag/retrieval.py`
- Workflow visibility: in-memory `WorkflowTracker` events sent by callbacks
- Tests: cart service, RAG retrieval and DeepEval response quality tests

## Verified implementation gaps

- There is no MCP server or MCP client implementation.
- CrewAI agents are not a master-orchestrated, typed-plan workflow.
- Agent tasks and crews do not define typed outputs or independent reviewer/replan stages.
- Cart mutations are direct CrewAI tools backed by HTTP, not MCP tools.
- Cart mutation endpoints do not implement server-generated idempotency keys.
- Customer session authorization is incomplete on some cart and order endpoints.
- Checkout and order creation do not include approval snapshots or approval expiry.
- The application has no durable support ticket or Gmail escalation workflow.
- Order and cart Excel synchronization needs verified failure-reporting behavior.
- RAG behavior, token budgets and workflow limits are not yet bounded or fully tested.
- There is no Playwright UI test suite.
- The repository has no dependency lock file.
- `docs/PIPELINE_SPEC.md` is absent.
- The current system Python environment does not expose the required CrewAI, MCP, FastAPI, SQLAlchemy or NiceGUI packages needed for a verified runtime baseline.

## V2 design decision

Keep the existing NiceGUI, FastAPI, PostgreSQL, SQLAlchemy, CrewAI and hybrid RAG baseline. Add MCP and orchestration incrementally without replacing V1 services or bypassing their authorization and transaction checks.

The first implementation phase is complete. Do not start Phase 2 until explicitly approved.

## Phase 2 status

- Phase 2 has been implemented and verified.
- Added a local stdio MCP product server with five read-only tools:
  `search_catalog`, `product_details`, `stock_status`, `product_price` and
  `catalog_categories`.
- Added a read-only `catalog://categories` resource and `find_products` prompt.
- Added an MCP stdio client for discovery and tool invocation.
- Verified discovery, resource discovery, prompt discovery and read-only
  invocation through `tests/test_product_mcp.py`: `1 passed`.
- The MCP catalog prefers PostgreSQL/SQLAlchemy when available and uses the
  bundled seed catalog when native database drivers are blocked by the local
  Windows Application Control policy.
- No cart or order mutation tools were added.

## Phase 3 status

- Phase 3 has been implemented and verified at the focused test level.
- Cart get, update and delete API routes now require a signed trusted customer session.
- Cart mutation services support server-bound idempotency keys and payload conflict
  detection.
- Added the `cart_mutations` Alembic migration for durable idempotency results.
- Added MCP cart tools: `get_cart`, `add_to_cart`, `update_cart_quantity` and
  `remove_from_cart`.
- Added an explicit **Cart command mode** switch to the NiceGUI AI dialog.
- Cart command parsing covers add, remove, update, show cart and bare-name add.
- Verification: `5 passed` across cart command parsing and MCP discovery tests;
  Python syntax compilation passed.

## Phase 4 status

- Phase 4 has been implemented and verified with focused tests.
- Added a Pydantic `TypedQuery` contract and `extract_query_intent` parser.
- Added typed intents for product search, cart command, order query, support query
  and unknown input.
- Added category, maximum price, quantity and product-name extraction.
- Added English and Tamil language detection.
- Added a CrewAI Query and Intent Agent to the agent registry.
- Wired the ecommerce flow to route using typed intent instead of only the legacy
  keyword chain.
- Verification: `11 passed` across query intent, cart command and MCP tests;
  Python syntax compilation passed.

## Phase 5 status

- Phase 5 has been implemented and verified with focused tests.
- Added Pydantic `PlanStep` and `MasterPlan` contracts with a six-action limit.
- Added deterministic master-plan construction for product, cart, support and order
  intents.
- Added Master Orchestrator and Workflow Reviewer agents to the CrewAI registry.
- The ecommerce flow now creates a real plan, emits a plan workflow event and
  includes the plan in its typed task and returned result.
- Verification: `14 passed` across master plan, query intent, cart command and MCP
  tests; Python syntax compilation passed.

## Phase 6 status

- Phase 6 has been implemented and verified with focused tests.
- Added a deterministic skincare-kit budget workflow with active stock and
  category checks.
- The workflow keeps recommendations under budget and never adds cart items unless
  explicitly requested later.
- Added Pydantic Beauty/Reviewer plans and sequential CrewAI Task/Crew contracts.
- Added a flow branch for "skincare kit" requests that emits delegation and review
  workflow events.
- Verification: `17 passed` across budget, master plan, query intent, cart and MCP
  tests; Python syntax compilation passed.

## Phase 7 status

- Phase 7 has been implemented and verified with focused tests.
- Added deterministic `ReviewResult` validation for response and source grounding.
- Added bounded replan decisions with a maximum of two replans and explicit stop
  reasons.
- Wired generic workflow completion to emit a review event and return the review
  result.
- Mutation retries remain disabled: writes require fresh authorization and
  idempotency enforcement outside prompts.
- Verification: `20 passed` across reviewer, budget, plan, query, cart and MCP tests;
  Python syntax compilation passed.

## Phase 8 status

- Phase 8 has been implemented and verified with focused tests.
- Added a `workflow_sessions` PostgreSQL/Alembic model for session-scoped messages
  and workflow state.
- Added sanitization for secret, token, password, payment and card fields.
- Added 50-message retention and persisted plan/review snapshots.
- The ecommerce flow emits explicit persistence success or failure workflow events.
- Verification: `22 passed` across state redaction, reviewer, budget, plan, query,
  cart and MCP tests; Python syntax compilation passed.

## Phase 9 status

- Phase 9 has been implemented and verified with focused tests.
- Added order approval snapshots, expiry, approval status and replay prevention.
- Checkout now requires a fresh approved, unexpired and exact cart snapshot.
- Added authorized order XLSX export with spreadsheet formula-injection protection.
- Added support-ticket models, migrations and signed support API routes.
- Added Gmail draft and mock transport support; real send remains disabled and
  delivery is not claimed.
- Verification: `25 passed` across approval-adjacent, Gmail, Excel safety and earlier
  focused tests; Python syntax compilation passed.

## Phase 11 status

- Phase 11 has been implemented and partially verified.
- Added Playwright as a test dependency and a NiceGUI storefront smoke test.
- The deterministic suite with plugin auto-loading disabled passed:
  `25 passed, 1 skipped`.
- The skipped Playwright check occurred because NiceGUI was not running.
- The full legacy suite cannot collect in this Windows environment because
  Application Control blocks SQLAlchemy Cython and PostgreSQL native modules.
- DeepEval, LangChain and Sentry dependency versions were pinned for compatibility;
  probabilistic LLM quality tests remain blocked until native database/LLM runtime
  execution is available.

## Phase 10 status

- Phase 10 has been implemented and verified at the syntax/test level.
- The NiceGUI AI dialog displays real agent workflow events and MCP tool
  start/completion/failure events.
- Master Plan and deterministic Review details are shown as safe expansions.
- MCP failures are labeled explicitly and no successful cart state is reported
  unless the tool invocation succeeds.
- Verification: existing focused suite remains applicable; Python syntax
  compilation passed.
