"""Check the resolved Cargo graph and the SDK's public transaction boundary."""
import json
import subprocess
import unittest

from hrlwm import World


class Boundaries(unittest.TestCase):
    def test_dependencies(self):
        metadata = json.loads(subprocess.check_output(
            ["cargo", "metadata", "--format-version", "1", "--locked"]
        ))
        names = {p["id"]: p["name"] for p in metadata["packages"]}
        workspace = set(metadata["workspace_members"])
        graph = {n["id"]: set(n["dependencies"]) for n in metadata["resolve"]["nodes"]}
        allowed = {
            "hrlwm-domain": set(),
            "hrlwm-journal": set(),
            "hrlwm-forecast": set(),
            "hrlwm": {"hrlwm-domain", "hrlwm-journal", "hrlwm-forecast"},
            "hrlwm-python": {"hrlwm"},
            "hrlwm-engine": {"hrlwm-forecast"},
            "hrlwm-rederive": set(),
        }
        for package in workspace:
            owner = names[package]
            direct = {names[d] for d in graph[package] & workspace}
            self.assertEqual(direct, allowed[owner], owner)
            stack, reached = [package], set()
            while stack:
                dep = stack.pop()
                if dep not in reached:
                    reached.add(dep)
                    stack.extend(graph[dep])
            deps = {names[d] for d in reached}
            if owner != "hrlwm-python":
                self.assertNotIn("pyo3", deps, owner)
            if owner in {"hrlwm-domain", "hrlwm-forecast", "hrlwm-engine", "hrlwm-rederive"}:
                self.assertNotIn("rusqlite", deps, owner)
            if owner in {"hrlwm-domain", "hrlwm-journal"}:
                self.assertNotIn("safetensors", deps, owner)

    def test_step_rejects_stale_input(self):
        with World(":memory:") as world:
            old = world.issue("a", 1, "x", 4)
            head = world.step(2, [("x", "y", 2)], point=old)
            with self.assertRaisesRegex(ValueError, "stale"):
                world.step(3, [], point=old)
            self.assertEqual(head, world.checkpoint())
