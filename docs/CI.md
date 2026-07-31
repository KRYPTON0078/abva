# Continuous integration

GitHub Actions workflow files require a token with the `workflow` scope to push.
Until that is enabled, run the matrix locally:

```bash
# Host unit tests (all platforms)
pip install pydantic typer rich pyelftools gymnasium numpy pytest
