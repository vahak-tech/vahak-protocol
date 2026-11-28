# vahak-protocol

Shared wire contract (`PROTOCOL_VERSION = "2.0"`), enums, error codes, and Ed25519 bundle signing schemas shared by the Vahak server and Vahan workers.

Depends only on `pydantic`.

## Development

```sh
uv sync
uv run pytest -q
uv run ruff check . && uv run ruff format --check .
uv run python tools/check_wheel.py
```
