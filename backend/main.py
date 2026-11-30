"""DAGForge API — pipeline structure validation (cycle detection).

Deployed as a Vercel Function: Vercel detects the FastAPI preset from
requirements.txt and loads the top-level `app` from main.py, so the same
file runs locally with uvicorn and in production unchanged.
"""

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Payload guards: the endpoint is public, stateless and unauthenticated.
MAX_NODES = 5_000
MAX_EDGES = 20_000

app = FastAPI(
    title="DAGForge API",
    description="Validates pipeline graphs built in the DAGForge editor.",
    version="1.1.0",
)

# The API is public, read-only and carries no cookies or auth headers, so a
# wildcard origin is safe here. allow_credentials must stay False: browsers
# reject "*" together with credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class PipelineData(BaseModel):
    nodes: List[Dict[str, Any]] = Field(default_factory=list)
    edges: List[Dict[str, Any]] = Field(default_factory=list)


class PipelineReport(BaseModel):
    num_nodes: int
    num_edges: int
    is_dag: bool
    cycle_nodes: List[str]


def _node_id(node: Dict[str, Any]) -> Optional[str]:
    node_id = node.get("id")
    return str(node_id) if node_id is not None else None


def analyze(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]) -> PipelineReport:
    """Kahn's algorithm. Nodes left with a non-zero in-degree after the
    topological sweep are exactly those sitting on (or fed by) a cycle."""

    adj_list: Dict[str, List[str]] = {}
    in_degree: Dict[str, int] = {}

    for node in nodes:
        node_id = _node_id(node)
        if node_id is None or node_id in adj_list:
            continue  # skip malformed and duplicate ids
        adj_list[node_id] = []
        in_degree[node_id] = 0

    counted_edges = 0
    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        if source is None or target is None:
            continue
        source, target = str(source), str(target)
        if source in adj_list and target in in_degree:
            adj_list[source].append(target)
            in_degree[target] += 1
            counted_edges += 1

    queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
    visited_count = 0

    while queue:
        current = queue.pop()
        visited_count += 1
        for neighbor in adj_list[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    total_nodes = len(adj_list)
    cycle_nodes = sorted(
        node_id for node_id, degree in in_degree.items() if degree > 0
    )

    return PipelineReport(
        num_nodes=total_nodes,
        num_edges=counted_edges,
        is_dag=visited_count == total_nodes,
        cycle_nodes=cycle_nodes,
    )


@app.get("/")
def read_root() -> Dict[str, str]:
    return {"Ping": "Pong"}


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/pipelines/parse", response_model=PipelineReport)
def parse_pipeline(data: PipelineData) -> PipelineReport:
    if len(data.nodes) > MAX_NODES or len(data.edges) > MAX_EDGES:
        raise HTTPException(
            status_code=413,
            detail=f"Pipeline too large (limit: {MAX_NODES} nodes / {MAX_EDGES} edges).",
        )
    return analyze(data.nodes, data.edges)
