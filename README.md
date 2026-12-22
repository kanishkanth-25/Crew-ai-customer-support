# Customer Support Optimization System

A learning project that accepts support tickets, finds relevant local knowledge, drafts a response with four CrewAI agents, and stores tickets and drafts in PostgreSQL.

The ticket database, Chroma vector store, Hugging Face inference, and Ollama inference are designed to run locally. Model files are downloaded on first use. The project does not connect to Zammad or search the public web.

## Workflow

```mermaid
flowchart LR
    subgraph LocalData["Your local data"]
        Articles["Support articles and historical resolutions"]
        TicketInput["Ticket message<br/>and customer ID"]
    end

    subgraph API["FastAPI"]
        Reindex["POST /knowledge/reindex"]
        Create["POST /tickets"]
        Process["POST /tickets/{ticket_id}/process"]
    end

    subgraph LocalServices["Local services"]
        HFEmbed["Hugging Face<br/>sentence embeddings"]
        Chroma[("Chroma<br/>knowledge vectors")]
        Postgres[("PostgreSQL<br/>tickets and drafts")]
        HFSentiment["Hugging Face<br/>sentiment analysis"]
        Ollama["Ollama<br/>local language model"]
    end

    subgraph Agents["CrewAI sequential agents"]
        Classifier["Ticket classifier"]
        Knowledge["Knowledge analyst"]
        Writer["Response writer"]
        QA["Quality reviewer"]
    end

    Articles --> Reindex --> HFEmbed --> Chroma
    TicketInput --> Create --> Postgres
    Postgres --> Process
    Process --> HFSentiment
    Process --> Chroma
    HFSentiment --> Classifier
    Chroma --> Knowledge
    Classifier --> Knowledge --> Writer --> QA
    Ollama --> Classifier
    Ollama --> Knowledge
    Ollama --> Writer
    Ollama --> QA
    QA --> Save["Save draft and status"] --> Postgres
```

1. Add `.md`, `.txt`, or text-based `.pdf` support articles to `backend/data/knowledge`. Optionally add curated historical resolutions to `backend/data/history`.
2. Call `POST /knowledge/reindex`. The app splits the sources into overlapping chunks, embeds them, and stores them in Chroma.
3. Create a ticket with `POST /tickets`. PostgreSQL assigns a ticket ID and sets its status to `new`.
4. Call `POST /tickets/{ticket_id}/process`. Hugging Face analyzes sentiment, Chroma retrieves relevant chunks, then the four agents run in sequence.
5. The QA agent returns a draft and escalation decision. The result is saved to PostgreSQL with status `draft_ready` or `needs_human`.

The app creates drafts for human review. It does not send replies to customers.

## Requirements

- Python 3.11
- PostgreSQL running locally
- Ollama for local LLM inference
- Internet access for the first download of Python packages and model files

CrewAI uses the local Ollama server at `http://localhost:11434` by default. The default model is `qwen3.5:4b`; choose a model size that fits your computer. See the [Ollama Windows install page](https://ollama.com/download/windows) and [Qwen 3.5 model page](https://ollama.com/library/qwen3.5).

## Setup on Windows

### 1. Create the Python environment

Run these commands from the `backend` folder:

```powershell
cd "E:\Crew AI\customer-support-ai\backend"
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Create the PostgreSQL database

If you have not created it already, connect to the default PostgreSQL database:

```powershell
psql -U postgres -h localhost -p 5432 -d postgres
```

At the `psql` prompt, create the app database:

```sql
CREATE DATABASE customer_ai;
\q
```

The app creates its `tickets` table at startup. It does not create the PostgreSQL database itself.

### 3. Configure the local connection

If `backend/.env` does not exist, copy the template from the `backend` folder with `Copy-Item .env.example .env`. Add or update the settings below using your PostgreSQL password. Keep `.env` private and do not commit it.

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/customer_ai
OLLAMA_MODEL=qwen3.5:4b
OLLAMA_BASE_URL=http://localhost:11434
```

If your database has a different name or username, update the URL to match it.

### 4. Install and start Ollama

Install Ollama for Windows, then download the configured model:

```powershell
ollama pull qwen3.5:4b
ollama list
```

The default embedding and sentiment models are downloaded from Hugging Face the first time they are used.

### 5. Start the API

From `backend`, with the virtual environment active:

```powershell
uvicorn main:app --reload
```

Useful pages:

- Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- Interactive API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Phase 4 — Evaluate sentiment locally

The ticket workflow uses the Hugging Face SST-2 model as a sentiment hint. It predicts positive or negative, with scores below 0.65 mapped to neutral. This fallback is not a trained neutral class.

From `backend` with the virtual environment active, run

```powershell
python -m app.sentiment.evaluate
python -m unittest discover -s tests
```

The evaluator prints accuracy, macro F1, per-label precision and recall, and a confusion matrix. Rows in the matrix are expected labels and columns are predicted labels. The included 27 examples are synthetic and are intended to demonstrate the evaluation process.

In a local run at the default threshold, accuracy was 0.6667 and macro F1 was 0.5556. All nine neutral examples were predicted negative. This sample is too small to establish real-world performance.

To evaluate your own reviewed examples, create a UTF-8 JSONL file with one object per line.

```json
{"text":"Where can I download my invoice?","label":"neutral"}
```

Use `negative`, `neutral`, or `positive` as the label. Remove personal information before using real messages and keep private datasets outside Git. Run

```powershell
python -m app.sentiment.evaluate --data path\to\labeled.jsonl --output sentiment-report.json
python -m app.sentiment.evaluate --threshold 0.80
```

The threshold option affects evaluation only. The ticket workflow still uses 0.65. For production neutral detection, evaluate a model trained on three sentiment classes against independently labeled support messages.

## Phase 5 — Structured CrewAI workflow

Each CrewAI task now has a Pydantic output schema. The classifier returns urgency and escalation fields, the knowledge analyst returns evidence and missing information, the response writer returns a draft, and QA returns the approval decision and final reply. The API stores these structured values as JSON in PostgreSQL.

The workflow validates every stage after CrewAI finishes. If any stage returns malformed output, the result is marked `approved: false` and `human_escalation: true` so an unsafe response is not sent. `app.crew.workflow_evaluation` provides deterministic contract checks for completed results. The test suite runs these checks in CI.

## Phase 6 — Human review

Generated replies remain drafts until a reviewer acts on them. Use `POST /tickets/{ticket_id}/review` from Swagger with one of these payloads:

```json
{"reviewer_id":"agent-7","action":"approve","comment":"Verified against policy"}
```

```json
{"reviewer_id":"agent-7","action":"edit","edited_reply":"Updated customer reply","comment":"Clarified the instructions"}
```

```json
{"reviewer_id":"agent-7","action":"reject","comment":"Needs billing team review"}
```

Approval sets the ticket status to `approved`. Editing saves the new reply and keeps it in `draft_ready` for another approval. Rejection sets the status to `rejected` and keeps human escalation enabled. Every action is stored in `result.review_history` with the reviewer ID, timestamp, comment, and previous reply.

## Phase 7 — Authentication, RBAC, and workflow tracing

Register a customer account with `POST /auth/register`, then log in with `POST /auth/login`. Login returns a JWT bearer token. Send that token in Swagger using the **Authorize** button.

Public registration always creates the `customer` role. Customer accounts can create tickets and see only their own ticket status and final reply. They cannot see classifications, RAG sources, prompts, agent outputs, QA notes, review history, or workflow traces. Agents and admins can process tickets and review drafts. Only admins can reindex knowledge and inspect internal traces.

Every processed ticket stores a local `workflow_trace` in PostgreSQL. The trace records the sentiment, classifier, knowledge, response, and QA stages. Admins can inspect it with `GET /tickets/{ticket_id}/trace`. This is local application tracing and does not send data to a third-party observability service.

Native CrewAI tracing can also monitor agent decisions, task timelines, LLM calls, and tool usage in the CrewAI AMP dashboard. Install the current CrewAI CLI, authenticate, and enable tracing:

```powershell
crewai login
crewai traces enable
```

Set `CREWAI_TRACING_ENABLED=true` in `backend/.env`, restart the API, and process a ticket. Open the trace link or the Traces page in the CrewAI AMP dashboard. Native tracing may upload prompts and model outputs to AMP, so review privacy requirements before enabling it for real customer data. The local PostgreSQL trace remains available to admins through the API.

Use a strong `JWT_SECRET_KEY` in `backend/.env`. Agent and admin accounts should be provisioned by an administrator or database seed rather than public registration.

To create the first staff account, run this from `backend`:

```powershell
python create_staff_user.py --email admin@example.com --role admin
```

The RAG layer can be checked independently before running a full CrewAI workflow. An authenticated agent or admin can call `GET /knowledge/search?query=password%20reset&limit=4` to inspect the Chroma chunks, source names, page numbers, and metadata returned to the Knowledge Analyst Agent.

## API examples

### Add a knowledge article

Create `backend/data/knowledge/password-reset.md` with content such as:

```markdown
# Password reset

Select “Forgot password?” on the sign-in page and follow the email instructions.
Never ask a customer to share their password.
```

Then execute `POST /knowledge/reindex` in `/docs`. The response reports the number of indexed chunks, for example:

```json
{"indexed_chunks": 1}
```

### Index PDFs and historical tickets

Place PDFs in `backend/data/knowledge` and reindex. PDF chunks include their page number. Scanned PDFs require OCR first, and encrypted PDFs must be decrypted before indexing.

For historical tickets, create `backend/data/history/resolved.jsonl`. Each line must be a separate JSON object with a ticket ID, issue, and verified resolution.

```json
{"ticket_id":"T-1001","issue":"Customer cannot reset their password.","resolution":"Use Forgot password on the sign-in page and follow the email link."}
```

Use reviewed resolutions and remove personal information before adding records. Historical tickets are imported from these local files, and PostgreSQL tickets are not automatically indexed. Keep real ticket exports out of Git.

Run `python -m pip install -r requirements.txt` from `backend` to install PDF support, then execute `POST /knowledge/reindex` in the API docs. Reindex after editing or removing source files. Managed chunks are refreshed and removed sources are cleaned up.

### Create a ticket

Execute `POST /tickets` with:

```json
{
  "customer_id": "customer-123",
  "message": "I forgot my password. How can I reset it?"
}
```

The response includes a generated `ticket_id`. Use that ID to process the saved ticket.

### Process and retrieve a ticket

Call `POST /tickets/{ticket_id}/process`, replacing `{ticket_id}` with the returned ID. The endpoint runs the agents and saves the draft and status in PostgreSQL.

Call `GET /tickets` to list tickets or `GET /tickets/{ticket_id}` to retrieve one ticket with its saved result. Ticket creation returns HTTP 201.

The list endpoint accepts `limit` (1 to 200), `offset` (zero or greater), and an optional `status` of `new`, `draft_ready`, or `needs_human`. For example, `GET /tickets?status=new&limit=20&offset=0` lists the first 20 new tickets.

### Process a ticket without saving it

`POST /tickets/process` accepts the ticket directly:

```json
{
  "customer_id": "customer-123",
  "message": "I forgot my password. How can I reset it?"
}
```

This direct endpoint does not create a PostgreSQL ticket record. Use `POST /tickets` followed by `POST /tickets/{ticket_id}/process` when you want ticket history saved.

## Project structure

```text
customer-support-ai/
├── .github/workflows/ci.yml  # GitHub Actions dependency check
├── backend/
│   ├── app/
│   │   ├── agents/            # LLM setup
│   │   ├── crew/              # Four-agent CrewAI workflow
│   │   ├── rag/               # Hugging Face embeddings and Chroma retrieval
│   │   ├── routes/            # FastAPI ticket routes
│   │   ├── sentiment/         # Hugging Face sentiment analysis
│   │   └── database.py        # PostgreSQL persistence
│   ├── data/knowledge/        # Local .md, .txt and .pdf articles
│   ├── data/history/          # Curated historical resolutions in JSONL
│   ├── main.py                # FastAPI app and startup
│   ├── requirements.txt
│   └── test_setup.py          # Dependency import check
└── README.md
```

## CI

The GitHub Actions workflow runs on pushes and pull requests. It installs `backend/requirements.txt` with Python 3.11 and runs `backend/test_setup.py` to check core imports. This project has CI configured; automated deployment (CD) has not been configured yet.
