# Aurelia Bank Agent

**A human-reviewed AI assistant for personal loan assessment.**

Aurelia Bank Agent is a demonstration application that helps loan officers assess personal loan applications using structured financial analysis, credit-policy retrieval, and AI-generated explanations.

The system combines deterministic financial calculations with a LangGraph-based assessment workflow and a React dashboard. It produces an explainable assessment report and supporting evidence for human review.

> **Demo only:** Aurelia Bank is fictional. All customer records and financial transactions are synthetic. The credit policy is illustrative and is not a real bank policy or a statement of applicable financial regulations. The system does not make autonomous lending decisions.

## Key Features

- **Loan application dashboard** — overview of applications and their review status.
- **Synthetic banking data** — customer profiles, loan applications, bank accounts, and transaction histories.
- **Financial analysis** — deterministic calculations of affordability and financial indicators.
- **Credit-policy retrieval** — retrieval of relevant sections from the synthetic Aurelia credit policy.
- **AI-generated assessment report** — structured findings and explanations supported by financial metrics and policy references.
- **Risk categorisation** — Green, Amber, or Red assessment categories to support prioritisation and review.
- **Human review workflow** — loan officers can record a decision or request further information.
- **Assessment history** — persisted assessment results and review records.

## Architecture

The project uses a hybrid architecture: deterministic Python logic handles financial calculations, while the LLM generates explanatory text using the analysis results and retrieved policy context.

```text
React + TypeScript Frontend
          |
          | REST API
          v
FastAPI Backend
          |
          v
LangGraph Assessment Workflow
          |
          +-- Application Intake
          |
          +-- Financial Analysis
          |      +-- Customer data
          |      +-- Bank accounts
          |      +-- Transaction history
          |      +-- Deterministic calculations
          |
          +-- Credit Policy Retrieval
          |      +-- PostgreSQL
          |      +-- pgvector
          |      +-- Gemini embeddings
          |
          +-- Assessment Report
                 +-- Gemini LLM
                 +-- Findings and explanations
                 +-- Risk category
                 +-- Policy references
          |
          v
Assessment Persistence
          |
          v
Human Review
```

### Technology Stack

| Component | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Agent orchestration | LangGraph |
| LLM | Google Gemini |
| Embeddings | Gemini Embedding |
| Document processing | Docling |
| Database | PostgreSQL |
| Vector search | pgvector |
| ORM | SQLAlchemy |
| Frontend | React, TypeScript |
| Build tool | Vite |
| Styling | Tailwind CSS |

## Project Structure

```text
aurelia-bank-agent/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   └── loan_assessment/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── rag/
│   │   ├── repositories/
│   │   └── schemas/
│   ├── config/
│   ├── knowledge_base/
│   │   ├── manifests/
│   │   └── sources/
│   │       └── demo/
│   ├── scripts/
│   │   ├── demo/
│   │   └── knowledge_base/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── package-lock.json
└── README.md
```

## Prerequisites

Install the following software before setting up the project:

- Python 3.12 or later
- Node.js 20.19 or later (or 22.12 or later)
- npm
- PostgreSQL 16
- pgvector PostgreSQL extension
- Google Gemini API key

The commands below assume a Linux environment or WSL.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/emranmasoumi/aurelia-bank-agent.git
cd aurelia-bank-agent
```

### 2. Configure PostgreSQL

Create a database user and database. Replace the example password with your own secure password.

```bash
sudo -u postgres psql
```

Execute:

```sql
CREATE USER aurelia_app WITH PASSWORD 'CHANGE_THIS_PASSWORD';
CREATE DATABASE aurelia OWNER aurelia_app;
\q
```

Install the pgvector extension for your PostgreSQL installation if it is not already available.

Then enable it in the application database:

```bash
psql -U aurelia_app -d aurelia -h localhost
```

```sql
CREATE EXTENSION IF NOT EXISTS vector;
\q
```

### 3. Configure the backend environment

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

Create the environment file:

```bash
cp .env.example .env
```

Edit `backend/.env`:

```dotenv
GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
GROQ_API_KEY=
DATABASE_URL=postgresql+psycopg://aurelia_app:YOUR_DATABASE_PASSWORD@localhost:5432/aurelia
```

Use the same database password configured in PostgreSQL. Do not commit this file or share API keys.

### 4. Initialise the database

From the `backend` directory, with the virtual environment activated:

```bash
python scripts/knowledge_base/create_tables.py
```

This initialises or verifies the database tables used by the knowledge base, banking data, assessments, and human reviews.

### 5. Generate synthetic demo data

```bash
python scripts/demo/seed_demo_data.py
```

The seed script creates synthetic records for demonstration:

- 20 customers
- 20 loan applications
- 20 bank accounts
- 1,104 transactions covering June–November 2026

All generated records use the `DEMO-` prefix. The script is designed to be safely re-run without duplicating its demo records.

### 6. Build the credit-policy knowledge base

The demo uses one synthetic credit-policy PDF:

`backend/knowledge_base/sources/demo/aurelia_personal_loan_credit_policy_demo_v1.pdf`

From the `backend` directory, run:

```bash
python scripts/knowledge_base/ingest.py
python scripts/knowledge_base/build_chunks.py
```

Find the generated chunk file:

```bash
find knowledge_base/processed/chunks -maxdepth 1 -name '*.jsonl' ! -name '*.embeddings.jsonl'
```

Use the generated chunk file as the input to the embedding script. For example:

```bash
python scripts/knowledge_base/embed_chunks.py \
  --input knowledge_base/processed/chunks/AUR-POL-PL-001_16ef3844e4ef.jsonl
```

If the generated filename differs, use the actual filename returned by `find`.

Load the embeddings into PostgreSQL:

```bash
python scripts/knowledge_base/load_embeddings.py \
  --document-id AUR-POL-PL-001
```

Run the retrieval smoke test:

```bash
python scripts/knowledge_base/test_retrieval.py
```

The processed documents, chunks, and embedding files are generated artifacts and are not required to be committed to Git. They can be recreated using the source PDF and the ingestion pipeline.

### 7. Start the backend

From the `backend` directory:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

The API is available at:

- API base: `http://localhost:8000/api/v1`
- Health check: `http://localhost:8000/api/v1/health`
- Swagger documentation: `http://localhost:8000/docs`

### 8. Configure and start the frontend

Open a second terminal:

```bash
cd aurelia-bank-agent/frontend
```

Install dependencies:

```bash
npm ci
```

Create the local environment file:

```bash
echo 'VITE_API_BASE_URL=http://localhost:8000/api/v1' > .env.local
```

Start the development server:

```bash
npm run dev
```

Open:

`http://localhost:5173`

## API Overview

The API is versioned under `/api/v1`.

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Backend health check |
| `/dashboard` | GET | Dashboard statistics |
| `/applications` | GET | List loan applications |
| `/applications/{application_id}/run` | POST | Run an assessment |
| `/applications/{application_id}/latest` | GET | Retrieve the latest assessment |
| `/assessments/{assessment_id}/review` | POST | Record a human review |

See the interactive API documentation at `http://localhost:8000/docs` for request and response schemas.

## Assessment Workflow

An assessment follows these stages:

1. **Application intake:** Load the selected application and associated customer and banking records.
2. **Financial analysis:** Calculate relevant financial indicators using deterministic Python logic.
3. **Policy retrieval:** Retrieve relevant sections of the synthetic credit policy.
4. **Report generation:** Use Gemini to produce an explanatory assessment report grounded in the analysis and retrieved policy context.
5. **Persistence:** Store the assessment and its supporting information.
6. **Human review:** Allow the loan officer to record a review outcome.

The risk categories are:

- **Green:** Lower-risk indicators in the context of this demonstration.
- **Amber:** Indicators requiring additional attention.
- **Red:** Higher-risk indicators requiring careful review.

These categories are illustrative review signals, not credit decisions or predictions of guaranteed repayment.

The human review workflow supports outcomes such as approval, rejection, requesting additional information, or deferring the review. The final decision remains with the human reviewer.

## Demo Data and Credit Policy

The application uses synthetic data generated specifically for this project.

The active knowledge-base source is the fictional **Aurelia Bank Personal Loan Credit Policy (Demo v1.0)**. It is an illustrative document created for demonstrating policy retrieval and explainable assessment.

It must not be interpreted as:

- A real bank's lending policy
- A regulatory document
- A legally binding credit assessment standard
- Evidence of actual customer eligibility

The old synthetic Markdown policy and previously used public annual-report documents are excluded from active ingestion.

## Development Checks

### Backend

Activate the backend virtual environment:

```bash
cd backend
source .venv/bin/activate
```

Check installed dependencies:

```bash
pip check
```

Run the available tests:

```bash
python -m pytest
```

### Frontend

```bash
cd frontend
npm run lint
npm run build
```

## Security and Responsible Use

- Never commit `.env` files, API keys, passwords, or other secrets.
- Use synthetic data for this demonstration.
- Do not submit real customer banking information or confidential documents to public AI services.
- Treat generated explanations as assistance for human review, not as authoritative decisions.
- Verify retrieved policy references and financial calculations before relying on an assessment.
- Do not use the synthetic credit policy as a real lending or regulatory standard.

## Current Scope and Limitations

This is an interview and portfolio demonstration, not a production banking platform.

The current scope includes:

- Synthetic customer and banking data
- Personal loan assessment
- One synthetic credit-policy source
- Local PostgreSQL and pgvector storage
- Gemini-powered report generation
- Human review workflow

It does not currently include:

- Live Open Banking integration
- Real customer onboarding
- Production authentication and authorisation
- Production-grade compliance controls
- Automated lending decisions
- Production deployment infrastructure

## License

This repository is intended as a demonstration and portfolio project. Add a license before redistributing or reusing the code.