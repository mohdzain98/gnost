"""Circular dependency detection on the file dependency graph."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Set, Tuple

from gnost.core.graph import DependencyGraph

Neighbors = Callable[[str], Set[str]]

IMPORT_TIME = "import-time"
DEFERRED = "deferred"


@dataclass
class Cycle:
    """A group of files that depend on each other.

    `kind` is "import-time" when the files import each other as the modules
    load (this can break at startup), or "deferred" when connecting the full
    group needs an import inside a function, a type-only import or a dynamic
    `import()`. A deferred group can contain smaller import-time groups.
    """

    files: List[str]
    example: List[str]  # one concrete loop, e.g. [a, b, a]
    kind: str


def strongly_connected_components(
    nodes: List[str], neighbors: Neighbors
) -> List[List[str]]:
    """Tarjan's algorithm, iterative so deep import chains cannot hit the
    recursion limit. Components come back sorted, in a stable order."""
    index: Dict[str, int] = {}
    low: Dict[str, int] = {}
    on_stack: Set[str] = set()
    stack: List[str] = []
    components: List[List[str]] = []
    counter = 0

    for root in sorted(nodes):
        if root in index:
            continue

        work = [(root, iter(sorted(neighbors(root))))]
        index[root] = low[root] = counter
        counter += 1
        stack.append(root)
        on_stack.add(root)

        while work:
            node, children = work[-1]
            advanced = False
            for child in children:
                if child not in index:
                    index[child] = low[child] = counter
                    counter += 1
                    stack.append(child)
                    on_stack.add(child)
                    work.append((child, iter(sorted(neighbors(child)))))
                    advanced = True
                    break
                if child in on_stack:
                    low[node] = min(low[node], index[child])
            if advanced:
                continue

            work.pop()
            if work:
                parent = work[-1][0]
                low[parent] = min(low[parent], low[node])
            if low[node] == index[node]:
                component = []
                while True:
                    member = stack.pop()
                    on_stack.discard(member)
                    component.append(member)
                    if member == node:
                        break
                components.append(sorted(component))

    return sorted(components)


def _is_cyclic(component: List[str], neighbors: Neighbors) -> bool:
    return len(component) > 1 or component[0] in neighbors(component[0])


def example_cycle(
    files: List[str],
    neighbors: Neighbors,
    *,
    first_edge: Optional[Tuple[str, str]] = None,
) -> List[str]:
    """A shortest loop back to its start, optionally through a given first edge."""
    members = set(files)
    if first_edge is None:
        start = files[0]
        parents: Dict[str, str] = {}
        queue = deque([start])
    else:
        start, target = first_edge
        parents = {target: start}
        queue = deque([target])

    while queue:
        node = queue.popleft()
        for dep in sorted(neighbors(node)):
            if dep not in members:
                continue
            if dep == start:
                chain = [node]
                while chain[-1] != start:
                    chain.append(parents[chain[-1]])
                return chain[::-1] + [start]
            if dep not in parents:
                parents[dep] = node
                queue.append(dep)
    return [start]


def find_cycles(graph: DependencyGraph) -> List[Cycle]:
    """Every cycle group in the graph, import-time ones first.

    A group is a strongly connected component of more than one file, or a file
    that imports itself. The eager subgraph gives the import-time groups;
    the full component is also reported as deferred if it needs deferred
    imports to connect its files. Groups are sorted by kind, then size
    (largest first), then name. Groups of Go files are left out (see
    `DependencyGraph.cycle_free`).
    """
    nodes = list(graph.all_nodes())
    cycles: List[Cycle] = []

    for component in strongly_connected_components(nodes, graph.dependencies_of):
        if not _is_cyclic(component, graph.dependencies_of):
            continue

        members = set(component)
        if members <= graph.cycle_free:
            continue

        def eager(node: str, members: Set[str] = members) -> Set[str]:
            return graph.eager_dependencies_of(node) & members

        eager_components = strongly_connected_components(component, eager)
        runtime = [c for c in eager_components if _is_cyclic(c, eager)]
        for group in runtime:
            cycles.append(Cycle(group, example_cycle(group, eager), IMPORT_TIME))

        if not runtime:
            cycles.append(
                Cycle(
                    component, example_cycle(component, graph.dependencies_of), DEFERRED
                )
            )
        elif len(eager_components) > 1:
            # The full component closes only by crossing eager components on
            # at least one deferred edge. Start the example with such an edge,
            # not an unrelated eager loop inside the larger group.
            component_of = {
                node: index
                for index, group in enumerate(eager_components)
                for node in group
            }
            first_edge = next(
                (src, dst)
                for src in component
                for dst in sorted(graph.dependencies_of(src) & members)
                if component_of[src] != component_of[dst]
                and (src, dst) in graph.deferred_edges
            )
            cycles.append(
                Cycle(
                    component,
                    example_cycle(
                        component, graph.dependencies_of, first_edge=first_edge
                    ),
                    DEFERRED,
                )
            )

    return sorted(cycles, key=lambda c: (c.kind != IMPORT_TIME, -len(c.files), c.files))
