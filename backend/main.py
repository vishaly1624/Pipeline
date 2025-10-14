from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for dev
    allow_methods=["*"],
    allow_headers=["*"],
)

class Edge(BaseModel):
    source: str
    target: str

class Pipeline(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Edge]

@app.post("/pipelines/parse")
async def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)

    # adjacency list
    adj = {n.get("id", str(i)): [] for i, n in enumerate(pipeline.nodes)}
    for e in pipeline.edges:
        adj.setdefault(e.source, []).append(e.target)

    # cycle detection
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {u: WHITE for u in adj}
    has_cycle = False

    def dfs(u):
        nonlocal has_cycle
        color[u] = GRAY
        for v in adj.get(u, []):
            if color[v] == WHITE:
                dfs(v)
            elif color[v] == GRAY:
                has_cycle = True
                return
        color[u] = BLACK

    for u in adj:
        if color[u] == WHITE:
            dfs(u)
        if has_cycle:
            break

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": not has_cycle,
    }
