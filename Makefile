PYTHON ?= python3
PY = .venv/bin/python
RUFF = .venv/bin/ruff
export PYTHONDONTWRITEBYTECODE := 1
export PYTHONUTF8 := 1

.PHONY: setup deps check lint build test docs-init docs-latest docs-pinned sync follow-docs scope forms
setup: docs-init deps
	@echo 'Ready. Use make check. Optional: make follow-docs.'

deps:
	$(PYTHON) -m venv .venv
	$(PY) -m pip install --disable-pip-version-check -r requirements-dev.txt

docs-init:
	$(PYTHON) tools/standards.py init

docs-latest:
	$(PYTHON) tools/standards.py latest

docs-pinned:
	$(PYTHON) tools/standards.py pinned

sync:
	UNIFYX_SYNC=1 git -c submodule.recurse=false pull --ff-only
	$(MAKE) docs-latest

follow-docs:
	$(PYTHON) tools/follow.py

forms:
	$(PYTHON) tools/forms.py --write

check: lint build test

lint:
	$(RUFF) format --check .
	$(RUFF) check .
	$(PY) -m tools.quality lint

build:
	$(PY) -m compileall -q -f tools tests
	$(PY) -m tools.quality build

test:
	$(PY) -m unittest discover -s tests -v
	$(PY) -m tools.quality test

scope:
	@test -n "$$TASK" && test -n "$$BASE" || { echo 'make scope TASK=/path/task.toml BASE=<sha>'; exit 2; }
	$(PY) tools/scope.py --task "$$TASK" --base "$$BASE"
