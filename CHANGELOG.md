# Changelog

All notable changes to `vahak-protocol` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this package adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-10

Initial public release on wire protocol version `2.0` (`PROTOCOL_VERSION = "2.0"`).

### Added
- **Version negotiation (`vahak_protocol.version`):** `PROTOCOL_VERSION`, `PROTOCOL_HEADER` (`X-Vahak-Protocol`), and minimum/maximum protocol compatibility checks.
- **Common types (`vahak_protocol.common`):** `WireModel`, strict UTC datetime validation (`UtcDatetime`), `BlockPolicy`, `StartMode`, `JobStatus`, `AttemptStatus`, `AttemptKind`, `TargetStatus`, `Scope`, `PurgeMode`, `StorageMode`, `RateRule`, and `Network`.
- **Device pairing & key rotation (`vahak_protocol.pairing`):** Pairing request/completion payloads, device token rotation, and Ed25519 pilot public key rotation (`RotatePilotKeyPayload`).
- **Grants, results & telemetry (`vahak_protocol.jobs`):** Attempt grant/result envelopes, `PREFLIGHT_ERRORS`, host pause/backoff signals, and heartbeat telemetry.
- **Bundle signing & sandbox contracts (`vahak_protocol.sandbox`):** `BundleManifest` (`needs_browser`, resource limits, allowed hosts), `BundleSignature` / `BundleSignatureClaims`, `signing_payload`, `key_fingerprint`, `pilot_key_rotation_payload`, `SandboxState`, `SandboxStatus`, and `SandboxSummary` (`exit_code`, `killed_by_limit`).
- **Events & content transport (`vahak_protocol.events`, `sync`, `relay`, `purge`):** Server-sent event payloads, `DeviceCommand` types, page metadata sync, Data Relay streaming, and purge contracts.
- **Errors (`vahak_protocol.errors`):** Typed `ErrorCode` enum, `HTTP_STATUS` mapping, and structured `ErrorBody` envelopes.
