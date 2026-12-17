"""Check shared agent files as data. Never run actions or skill scripts."""

import re
import tomllib
from pathlib import Path

import yaml

from tools.scope import sensitive

NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
RESOURCES = {
    "references": {".md"},
    "assets": {".json", ".txt", ".png", ".jpeg", ".jpg", ".webp", ".md"},
    "scripts": {".py", ".sh", ".js"},
}
COMMANDS = ("make help", "make lint", "make build", "make test", "make check")
DISABLED = ("shell_tool", "apps", "plugins", "request_permissions_tool")


class UniqueLoader(yaml.SafeLoader):
    """Prevent YAML consumers from seeing conflicting values for a key."""

    def compose_node(self, parent, index):
        if self.peek_event().anchor is not None:
            raise ValueError("Unexpected YAML anchor or alias")
        node = super().compose_node(parent, index)
        if node.tag == "tag:yaml.org,2002:merge":
            raise ValueError("Unexpected YAML merge key")
        return node

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError("Duplicate key")
        return result


def fields(data, *keys):
    return isinstance(data, dict) and data.keys() == set(keys)


def text_fields(data, *keys):
    return fields(data, *keys) and all(
        isinstance(s, str) and s.strip() for s in data.values()
    )


def environment(data):
    return (
        fields(data, "version", "name", "setup", "actions")
        and type(data["version"]) is int
        and data["version"] == 1
        and isinstance(data["name"], str)
        and data["name"].strip()
        and data["setup"] == {"script": ""}
        and isinstance(data["actions"], list)
        and data["actions"]
        and all(
            text_fields(action, "name", "icon", "command")
            and action["icon"] == "test"
            and action["command"] in COMMANDS
            for action in data["actions"]
        )
    )


def codex(path):
    if path.suffix != ".toml":
        return False
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    if str(path) == ".codex/environments/environment.toml":
        return environment(data)
    if str(path) == ".codex/config.toml":
        agents = data.get("agents")
        key = "max_concurrent_threads_per_session"
        if not fields(data, "agents") or not fields(agents, key):
            return False
        return type(agents[key]) is int and 1 <= agents[key] <= 6
    features = data.pop("features", None)
    return (
        re.fullmatch(rf"\.codex/agents/{NAME}\.toml", str(path))
        and text_fields(data, "name", "description", "developer_instructions")
        and data["name"] == path.stem
        and fields(features, *DISABLED)
        and all(v is False for v in features.values())
    )


def skill(path, paths):
    match = re.fullmatch(rf"\.agents/skills/({NAME})/(.+)", str(path))
    if not match or len(match[1]) > 64:
        return False
    root = f".agents/skills/{match[1]}/SKILL.md"
    if root not in paths:
        return False
    if match[2] == "SKILL.md":
        doc = path.read_text(encoding="utf-8")
        header, fence, body = doc.partition("\n---\n")
        if not fence or not header.startswith("---\n") or not body.strip():
            return False
        meta = yaml.load(header, Loader=UniqueLoader)
        return (
            text_fields(meta, "name", "description")
            and meta["name"] == match[1]
            and len(meta["description"]) <= 1024
        )
    if match[2] == "agents/openai.yaml":
        meta = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
        return fields(meta, "interface") and text_fields(
            meta["interface"],
            "display_name",
            "short_description",
            "default_prompt",
        )
    return (
        len(path.parts) >= 5
        and not any(part.startswith(".") for part in path.parts[3:])
        and path.suffix in RESOURCES.get(path.parts[3], ())
        and not sensitive(str(path.with_suffix("")))
    )


def check_agent_file(path: Path, paths: set[str]) -> None:
    if (
        path.resolve() != path.absolute()
        or not path.is_file()
        or path.stat().st_mode & 0o111
    ):
        raise ValueError(f"Expected ordinary non-executable file: {path}")
    try:
        valid = codex(path) if path.parts[0] == ".codex" else skill(path, paths)
        if valid:
            return
    except (ValueError, yaml.YAMLError, RecursionError):
        # Never print user-supplied configuration values to CI logs.
        pass
    raise ValueError(f"Invalid agent configuration: {path}")
