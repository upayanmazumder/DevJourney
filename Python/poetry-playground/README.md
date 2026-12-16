# Poetry Quick Reference

## What is Poetry?

Python dependency and project manager. Handles dependencies, virtual environments, lockfiles and builds.

## Important files

- `pyproject.toml` - Project metadata and dependency declarations.
- `poetry.lock` - Exact resolved dependency versions.
- `.venv/` - Virtual environment (if configured locally).

## Project setup

```bash
poetry init
poetry install
poetry install --only main
```

## Dependency management

```bash
poetry add requests
poetry add pytest --group dev
poetry remove requests
poetry remove pytest --group dev
```

## Version constraints

| Syntax    | Meaning         |
| --------- | --------------- |
| `^1.2.3`  | >=1.2.3, <2.0.0 |
| `~1.2.3`  | >=1.2.3, <1.3.0 |
| `>=1,<2`  | Explicit range  |
| `==1.2.3` | Exact version   |

## Lockfile management

```bash
poetry lock
poetry update
poetry update requests
poetry install
```

- `lock`: Resolve dependencies and update lockfile.
- `update`: Resolve newer compatible versions.
- `install`: Install locked dependencies.

## Virtual environments

```bash
poetry env info
poetry env list
poetry env info --path
poetry env activate
poetry env remove --all
```

## Running commands

```bash
poetry run python main.py
poetry run pytest
poetry run python -m pip list
```

## Inspecting dependencies

```bash
poetry show
poetry show --tree
poetry show --only main
poetry show --only dev
```

## Useful concepts

- Direct dependency: Package explicitly added to your project.
- Transitive dependency: Package required by another dependency.
- Dependency group: Separates development, testing and other dependencies.
- Lockfile: Makes installations reproducible.
- Virtual environment: Isolates project dependencies from system Python.

## Remember

- Use `poetry add`, not `pip install`, for project dependencies.
- Commit both `pyproject.toml` and `poetry.lock`.
- Use `poetry install` for reproducible setups.
- Use `poetry update` when intentionally upgrading dependencies.
