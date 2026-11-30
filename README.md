# DAGForge

Visual pipeline builder for creating and validating DAGs (Directed Acyclic Graphs).

## 🌐 Live Demo

[DAGForge Link](https://dagforge.vercel.app/)

## Features

- Drag-and-drop pipeline editor
- Custom node types
- DAG cycle detection with the nodes on the cycle reported back
- React Flow visualization
- FastAPI backend running as a serverless function
- Local fallback validation when the API is unreachable

## Tech Stack

- React
- React Flow
- Zustand
- FastAPI
- Python

## Project Structure

```text
dagforge/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .python-version
├── frontend/
│   ├── src/
│   │   └── lib/          # api client + local DAG check
│   ├── public/
│   ├── package.json
│   └── package-lock.json
└── README.md
```

## API

`POST /pipelines/parse`

```jsonc
// request
{ "nodes": [{ "id": "node-1" }], "edges": [{ "source": "node-1", "target": "node-2" }] }

// response
{ "num_nodes": 2, "num_edges": 1, "is_dag": true, "cycle_nodes": [] }
```

`cycle_nodes` lists every node left on (or fed by) a cycle — empty when the graph is a valid DAG.
`GET /health` returns `{"status": "ok"}`.

## Run Locally

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Backend: `http://127.0.0.1:8000` (docs at `/docs`)

### Frontend

```bash
cd frontend
cp .env.example .env.local   # set REACT_APP_API_URL=http://127.0.0.1:8000
npm install
npm start
```

Frontend: `http://localhost:3000`

## Deployment

Both halves run on Vercel as two projects from this one repository.

### Frontend project

- Root Directory: `frontend`
- Environment variable: `REACT_APP_API_URL=https://<backend-project>.vercel.app` (no trailing slash)

### Backend project

- Root Directory: `backend`
- No extra configuration: Vercel detects the FastAPI preset from `requirements.txt`
  and loads the `app` object from `main.py`, routing every request to it.
- `.python-version` pins Python 3.12.

The backend is stateless, so it fits a serverless function exactly: no always-on
container to keep awake and no cold-start sleep window.

If `REACT_APP_API_URL` is unset or the API does not answer within 8 seconds, the
editor validates the graph in the browser with the same algorithm and labels the
result as a local check.
