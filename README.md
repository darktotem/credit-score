# Universal Credit Score System

A full-stack credit reporting and scoring platform for consumers, subscribers, and system administrators. The system manages consumer credit profiles, tradelines and inquiries, consent grants, credit reports and scores, statement and collateral data, disputes and evidence, MFA, and role-based audit trails.

## Features

- Consumer profiles and masked credit reports
- Credit scoring based on payment history, utilization, debt, inquiries, and related financial data
- Subscriber and consent management
- Tradeline ingestion and pending-tradeline matching
- Bank statement parsing and cash-flow analysis
- Collateral, pledge, and investment data
- Dispute submission, evidence uploads, review, resolution, and SLA tracking
- JWT authentication with refresh/logout support and MFA
- Role-based access control for consumers, subscribers, handlers, compliance staff, and administrators
- Audit logging for sensitive operations

## Tech Stack

### Server

- Python 3
- Flask
- Flask-SQLAlchemy and SQLAlchemy
- Flask-Migrate / Alembic
- Flask-JWT-Extended
- Marshmallow
- Flask-CORS
- PostgreSQL with SQLite support for tests
- Gunicorn for production serving
- pytest for tests
- SendGrid, pyotp, bcrypt, and Flasgger for integrations and supporting features

### Client

- React 19
- TypeScript 6
- Vite 8
- ESLint
- React DOM

The current client is a Vite starter application; the server API is implemented independently under `Server/`.

## Project Structure


## Prerequisites

- Git
- Python 3.10 or newer
- Pipenv
- Node.js 20 or newer
- npm
- PostgreSQL 14 or newer for normal local development

## Clone the Project

```bash
git clone git@github.com:darktotem/credit-score.git
cd credit-score
```

For HTTPS:

```bash
git clone https://github.com/darktotem/credit-score.git
cd credit-score
```

## Server Setup

From the repository root:

```bash
cd Server
pipenv install 
```

Create a local PostgreSQL database, for example:

```sql
CREATE DATABASE crb;
```

Set environment variables before starting Flask:

```bash
export DATABASE_URL="postgresql+psycopg://<username>:<password>@localhost:5432/<database>"
export JWT_SECRET_KEY="<your-secure-random-secret>"
export DISPUTE_UPLOAD_FOLDER="instance/dispute_evidence"

```

The server defaults to:

```text
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/crb
JWT_SECRET_KEY=dev-change-me
DISPUTE_UPLOAD_FOLDER=instance/dispute_evidence
```

Do not use the development JWT secret in production.

Initialize or upgrade the database if migrations are present:

```bash
pipenv run flask --app app db upgrade
```

Optionally seed the database:

```bash
pipenv run python seed.py
```

Start the server:

```bash
pipenv run python app.py
```

The API runs at:

```text
http://127.0.0.1:5000
```

Useful API prefixes include `/api/auth`, `/api/consumers`, `/api/subscriber`, `/api/admin`, and `/api/disputes`.

## Client Setup

In a separate terminal, from the repository root:

```bash
cd client
npm install
npm run dev
```

The Vite development server starts at the URL printed in the terminal, normally:

```text
http://localhost:5173
```

Create a production build with:

```bash
npm run build
```

Preview the production build locally:

```bash
npm run preview
```

## Run Both Locally

Use two terminals:

```bash
# Terminal 1: server
cd server
pipenv run python app.py
```

```bash
# Terminal 2: client
cd client
npm run dev
```

The client and server run on separate ports during development.

## Tests

Run the server test suite:

```bash
cd server
pipenv run pytest
```

The tests use an in-memory SQLite database, so PostgreSQL is not required for the test suite.

Run client lint and build checks:

```bash
cd client
npm run lint
npm run build
```

## Production Serving

The Flask server can be served with Gunicorn:

```bash
cd cerver
pipenv run gunicorn --bind 0.0.0.0:8000 app:app
```

Configure `DATABASE_URL`, `JWT_SECRET_KEY`, and any provider-specific environment variables outside the source code when deploying.
