# vahak-protocol

Shared wire contract (`PROTOCOL_VERSION = "2.0"`), enums, error envelopes, and Ed25519 bundle-signing schemas shared between [Vahak](https://github.com/vahak-tech/vahak) (the fleet control plane) and [Vahan](https://github.com/vahak-tech/vahan) (the worker node).

Depends only on `pydantic`.

## Installation

```sh
pip install vahak-protocol
```

or with `uv`:

```sh
uv add vahak-protocol
```

## What's Inside

- `vahak_protocol.version`: `PROTOCOL_VERSION`, `PROTOCOL_HEADER` (`X-Vahak-Protocol`), and version compatibility helpers
- `vahak_protocol.common`: `WireModel`, UTC datetime validators, status/mode enums, `RateRule`, and `Network`
- `vahak_protocol.pairing`: Device pairing codes, owner-approval requests, and token rotation models
- `vahak_protocol.jobs`: Attempt grant, result reporting, preflight errors (`PREFLIGHT_ERRORS`), and heartbeat schemas
- `vahak_protocol.sandbox`: Ed25519 bundle signing claims (`signing_payload`, `key_fingerprint`, `pilot_key_rotation_payload`), manifests (`needs_browser`), and sandbox telemetry
- `vahak_protocol.events`: Server-sent event payloads, host politeness states, and worker commands (`RotatePilotKeyPayload`, etc.)
- `vahak_protocol.sync`, `relay`, `purge`: Page metadata, on-demand content relay, S3 push, and purge contracts
- `vahak_protocol.errors`: Typed `ErrorCode` enum, `HTTP_STATUS` map, and `ErrorBody`

## Development

```sh
uv sync
uv run pytest -q
uv run ruff check . && uv run ruff format --check .
uv run python tools/check_wheel.py
```

See [`CHANGELOG.md`](CHANGELOG.md) for release history.

## License

Licensed under the [Apache License 2.0](LICENSE).
