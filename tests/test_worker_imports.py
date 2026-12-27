"""Worker dependencies stay acyclic, including imports inside functions."""

import ast
import unittest

import support


def worker_graph():
    paths = sorted((support.REPO / "framework/lib/ravdo").glob("worker*.py"))
    graph = {path.stem: set() for path in paths}
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                if node.level == 1:
                    names = [node.module] if node.module else [a.name for a in node.names]
                elif node.module == "ravdo":
                    names = [a.name for a in node.names]
                else:
                    names = [(node.module or "").removeprefix("ravdo.")]
            elif isinstance(node, ast.Import):
                names = [a.name.removeprefix("ravdo.") for a in node.names]
            else:
                continue
            graph[path.stem].update(
                name.split(".")[0] for name in names if name.split(".")[0] in graph
            )
    return graph


class WorkerImportsTest(unittest.TestCase):
    def test_worker_imports_have_no_cycle(self):
        graph = worker_graph()
        visited = set()

        def visit(name, trail):
            self.assertNotIn(name, trail, " -> ".join([*trail, name]))
            if name in visited:
                return
            for dependency in sorted(graph[name]):
                visit(dependency, [*trail, name])
            visited.add(name)

        for name in sorted(graph):
            visit(name, [])
