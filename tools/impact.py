"""只读查询已登记的组件依赖和可能受变更影响的调用方。"""

import argparse
import json
import re
import subprocess
import tomllib
from pathlib import Path

from tools.quality import registry
from tools.scope import changed_paths
from tools.scope import sensitive


def diagram(components: list[dict]) -> str:
    """Keep Mermaid identifiers independent from repository paths."""
    lines = ["flowchart LR"]
    if not components:
        lines.append('    empty["未登记组件"]')
    ids = {item["path"]: f"c{i}" for i, item in enumerate(components)}
    for item in components:
        root = item["path"]
        label = re.sub(r"[^\w./-]", lambda m: f"#{ord(m[0])};", root)
        if "depends_on" not in item:
            label += " (依赖未声明)"
        lines.append(f'    {ids[root]}["{label}"]')
    for item in components:
        for target in item.get("depends_on", []):
            lines.append(f"    {ids[item['path']]} --> {ids[target]}")
    return "\n".join(lines)


def impact(components: list[dict], paths: set[str]) -> dict:
    """Follow reverse edges once, even when components form a cycle."""
    callers = {item["path"]: set() for item in components}
    undeclared = []
    for item in components:
        if "depends_on" not in item:
            undeclared.append(item["path"])
        for target in item.get("depends_on", []):
            callers[target].add(item["path"])

    direct = set()
    unmapped = set(paths)
    for path in paths:
        if (
            not path.isprintable()
            or "\\" in path
            or {"", ".", ".."}.intersection(path.split("/"))
            or sensitive(path)
        ):
            continue
        for root in callers:
            if path == root or path.startswith(root + "/"):
                direct.add(root)
                unmapped.remove(path)
                break

    affected = direct.copy()
    pending = list(direct)
    while pending:
        for caller in callers[pending.pop()] - affected:
            affected.add(caller)
            pending.append(caller)
    return {
        "direct": sorted(direct),
        "dependents": sorted(affected - direct),
        "unmapped": sorted(unmapped),
        "undeclared": sorted(undeclared),
        "full_review": bool(not components or unmapped or undeclared),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    graph = commands.add_parser("map")
    query = commands.add_parser("impact")
    for cmd in (graph, query):
        cmd.add_argument("--example", action="store_true")
    source = query.add_mutually_exclusive_group(required=True)
    source.add_argument("--base")
    source.add_argument("--path", action="append")
    args = parser.parse_args()
    try:
        config = Path("examples/impact.toml" if args.example else "unifyx.toml")
        if not config.is_file() or config.resolve() != config.absolute():
            raise ValueError(f"请检查注册表 {config}")
        with config.open("rb") as stream:
            components = registry(tomllib.load(stream))
        if args.command == "map":
            print(diagram(components))
        else:
            paths = set(args.path) if args.path else changed_paths(args.base)
            print(json.dumps(impact(components, paths)))
    except subprocess.CalledProcessError:
        parser.error("请核对 Git 仓库及 --base 是否为 HEAD 的祖先")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
