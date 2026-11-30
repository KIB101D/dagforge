// Mirror of the backend's Kahn's-algorithm check (backend/main.py).
// Used as a local fallback when the API is unreachable, so the editor
// still gives an answer instead of a dead end.

export const analyzePipeline = (nodes = [], edges = []) => {
  const adjList = new Map();
  const inDegree = new Map();

  nodes.forEach((node) => {
    if (node?.id === undefined || node?.id === null) return;
    const id = String(node.id);
    if (adjList.has(id)) return; // skip duplicate ids
    adjList.set(id, []);
    inDegree.set(id, 0);
  });

  let countedEdges = 0;
  edges.forEach((edge) => {
    if (edge?.source === undefined || edge?.target === undefined) return;
    const source = String(edge.source);
    const target = String(edge.target);
    if (!adjList.has(source) || !inDegree.has(target)) return;
    adjList.get(source).push(target);
    inDegree.set(target, inDegree.get(target) + 1);
    countedEdges += 1;
  });

  const queue = [];
  inDegree.forEach((degree, id) => {
    if (degree === 0) queue.push(id);
  });

  let visitedCount = 0;
  while (queue.length > 0) {
    const current = queue.pop();
    visitedCount += 1;
    adjList.get(current).forEach((neighbor) => {
      const next = inDegree.get(neighbor) - 1;
      inDegree.set(neighbor, next);
      if (next === 0) queue.push(neighbor);
    });
  }

  const cycleNodes = [];
  inDegree.forEach((degree, id) => {
    if (degree > 0) cycleNodes.push(id);
  });

  return {
    num_nodes: adjList.size,
    num_edges: countedEdges,
    is_dag: visitedCount === adjList.size,
    cycle_nodes: cycleNodes.sort(),
  };
};
