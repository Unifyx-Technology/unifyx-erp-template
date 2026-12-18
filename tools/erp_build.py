"""Check Compose build inputs without running Docker or reading .env."""

import re
from pathlib import Path

import yaml

from tools.layout import check_entry

ROOT_FILES = {"Dockerfile", ".dockerignore", "compose.yaml"}
BUILD = ["docker", "compose", "-f", "../../compose.yaml", "build"]


def check_service(services: dict, name: str, root: str) -> None:
    service = services.get(name)
    build = service.get("build") if isinstance(service, dict) else None
    if isinstance(build, str):
        build = {"context": build}
    if not isinstance(build, dict):
        raise ValueError(f"{root}: missing Compose build for {name}")
    context = build.get("context", ".")
    if (
        not isinstance(context, str)
        or not context
        or Path(context) != Path(root)
        or build.get("dockerfile", "Dockerfile") != "Dockerfile"
        or "dockerfile_inline" in build
    ):
        raise ValueError(f"{root}: check Dockerfile and context for {name}")


def check_builds(components: list[dict], paths: set[str]) -> None:
    for name in sorted(ROOT_FILES):
        check_entry(name, paths)
    try:
        config = yaml.safe_load(
            Path("compose.yaml").read_text(encoding="utf-8")
        )
    except yaml.YAMLError as error:
        raise ValueError("Invalid compose.yaml") from error
    services = config.get("services") if isinstance(config, dict) else None
    if not isinstance(services, dict):
        raise ValueError("Expected services in compose.yaml")
    check_service(services, "erp-contract", ".")
    # Keep the reference runner isolated and let its own test exit code decide CI.
    contract = services["erp-contract"]
    allowed = {"build", "network_mode", "read_only", "cap_drop", "security_opt"}
    if (
        contract.keys() - allowed
        or contract.get("network_mode") != "none"
        or contract.get("read_only") is not True
        or contract.get("cap_drop") != ["ALL"]
        or contract.get("security_opt") != ["no-new-privileges:true"]
    ):
        raise ValueError("Keep erp-contract isolated with its original command")
    for item in components:
        root = item["path"]
        args = item["build"]
        if args[:-1] != BUILD or not re.fullmatch(
            r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args[-1]
        ):
            raise ValueError(f"{root}: specify a Docker Compose build service")
        check_service(services, args[-1], root)
        for name in ("Dockerfile", ".dockerignore"):
            check_entry(f"{root}/{name}", paths)
