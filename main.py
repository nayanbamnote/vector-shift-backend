from fastapi import FastAPI, Request
from typing import Dict, Any
import json
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any

app = FastAPI()

# ✅ Add this middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],  # or ["*"] to allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
async def parse_pipeline(request: Request):
    try:
        # Parse the JSON data from the request body
        pipeline_data = await request.json()
        
        # Extract nodes and edges
        nodes = pipeline_data.get('nodes', {})
        edges = pipeline_data.get('edges', {})
        
        # Count nodes and edges
        num_nodes = len(nodes)
        num_edges = len(edges)
        
        # Check if the graph forms a DAG using topological sort
        is_dag = is_directed_acyclic_graph(nodes, edges)
        
        return {
            'num_nodes': num_nodes,
            'num_edges': num_edges,
            'is_dag': is_dag
        }
        
    except Exception as e:
        return {'error': str(e)}

def is_directed_acyclic_graph(nodes: Dict[str, Any], edges: Dict[str, Any]) -> bool:
    """
    Check if the graph formed by nodes and edges is a Directed Acyclic Graph (DAG)
    using Kahn's algorithm for topological sorting.
    """
    if not nodes:
        return True
    
    # Build adjacency list and calculate in-degrees
    graph = {}
    in_degree = {}
    
    # Initialize all nodes
    for node_id in nodes.keys():
        graph[node_id] = []
        in_degree[node_id] = 0
    
    # Build the graph from edges
    for edge_id, edge_data in edges.items():
        source = edge_data.get('source')
        target = edge_data.get('target')
        
        if source in graph and target in graph:
            graph[source].append(target)
            in_degree[target] += 1
    
    # Find all nodes with no incoming edges
    queue = [node for node, degree in in_degree.items() if degree == 0]
    processed_count = 0
    
    # Process nodes with no incoming edges
    while queue:
        current = queue.pop(0)
        processed_count += 1
        
        # Reduce in-degree for all neighbors
        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    # If we processed all nodes, it's a DAG
    return processed_count == len(nodes)
