# Continuous integration

GitHub Actions workflow files require a token with the `workflow` scope to push.
Until that is enabled, run the matrix locally:

```bash
# Host unit tests (all platforms)
pip install pydantic typer rich pyelftools gymnasium numpy pytest
pytest -q
abva doctor --deploy || python -c "from abva.health import doctor; print(doctor())"

# Linux / macOS / Windows with Docker
docker compose build
./scripts/run_docker.sh eval   # or scripts/run_docker.ps1 on Windows

# Podman
./scripts/run_podman.sh version
```

Suggested Actions jobs when credentials allow:

- OS matrix: `ubuntu-latest`, `windows-latest`, `macos-latest` → pytest only
- `ubuntu-latest` → `docker compose build` + smoke `abva version`
