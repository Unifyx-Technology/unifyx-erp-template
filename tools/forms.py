"""Render the company's two issue forms and PR form from the docs gitlink."""

import argparse
import re
import tomllib
from pathlib import Path

if __package__:
    from .standards import DOCS
    from .standards import check_layout
else:
    from standards import DOCS
    from standards import check_layout

SOURCES = DOCS / "文档模板"
TARGET = Path(".github")
NOTICE = "<!-- Adapted from Unifyx docs (Apache-2.0). Edit tools/forms.py and run make forms. -->"


def render() -> dict[Path, str]:
    check_layout()
    forms = {}
    with Path("unifyx.toml").open("rb") as stream:
        profile = tomllib.load(stream)["profile"]
    if not re.fullmatch("[a-z][a-z0-9-]*", profile):
        raise ValueError("Invalid profile")
    extra = ""
    if profile != "base":
        extra = "\n" + Path(profile, "CHECKLIST.md").read_text(encoding="utf-8")
    task = (SOURCES / "AI 开发任务单.md").read_text(encoding="utf-8")
    if "```markdown\n" not in task:
        raise ValueError("Review AI 开发任务单.md before updating the forms.")
    details = task.split("```markdown\n", 1)[1].split("\n```", 1)[0]
    for source, slug in (
        ("Bug Report.md", "bug-report.md"),
        ("Feature Request.md", "feature-request.md"),
    ):
        body = (SOURCES / source).read_text(encoding="utf-8").rstrip()
        if not body.startswith("---\n") or "\n---\n" not in body:
            raise ValueError(f"Missing GitHub front matter in {source}.")
        forms[TARGET / "ISSUE_TEMPLATE" / slug] = (
            f"{body}\n\n{NOTICE}\n\n## AI 协作（启用时填写）\n\n"
            f"{details.replace('## ', '### ')}\n" + extra
        )
    pr = (SOURCES / "Pull Request.md").read_text(encoding="utf-8").rstrip()
    forms[TARGET / "pull_request_template.md"] = (
        f"{NOTICE}\n{pr}\n\n"
        "## 任务边界\n\n"
        "请粘贴核对后的脱敏任务单，使用唯一的 `toml` 代码块。"
        "字段见 `examples/task.toml`。\n\n"
        "- [ ] 已核对授权范围、完整差异和实际验证结果。\n"
        "- [ ] 仓库负责人合并前须确认分支已同步主线、必需检查通过且讨论已解决。\n"
        + extra
    )
    return forms


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for path, expected in render().items():
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8")
        elif not path.is_file() or path.read_text(encoding="utf-8") != expected:
            raise SystemExit(f"{path} differs. Run make forms and review.")


if __name__ == "__main__":
    main()
