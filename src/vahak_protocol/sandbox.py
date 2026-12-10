"""Bundles, the pinned pilot key and what a Vahan reports about its sandbox."""

import base64
import hashlib
import json
from enum import Enum
from typing import Any

from pydantic import Field

from vahak_protocol.common import Id, UtcDatetime, WireModel

SHA256_PATTERN = r"^[0-9a-f]{64}$"
BUNDLE_SIGNATURE_HEADER = "X-Vahak-Signature"


class SandboxState(str, Enum):
    ok = "ok"
    unavailable = "unavailable"
    unsafe = "unsafe"
    disabled_by_owner = "disabled_by_owner"
    unknown = "unknown"

    @classmethod
    def _missing_(cls, value: object) -> "SandboxState":
        return cls.unknown


class BundleLimits(WireModel):
    memory_mb: int = Field(ge=16)
    cpus: float = Field(gt=0)
    pids: int = Field(ge=1)
    timeout_s: int = Field(ge=1)
    output_bytes: int = Field(ge=1)


class BundleManifest(WireModel):
    entrypoint: str = Field(min_length=1, max_length=255)
    python_version: str
    packages: list[str] = Field(default_factory=list)
    allowed_hosts: list[str] = Field(default_factory=list)
    limits: BundleLimits
    needs_browser: bool = False
    parameters_schema: dict[str, Any] | None = None


class BundleRef(WireModel):
    """What a grant's ``instruction`` holds."""

    bundle_id: Id
    sha256: str = Field(pattern=SHA256_PATTERN)
    version: int = Field(ge=1)
    entrypoint: str = Field(min_length=1, max_length=255)
    params: dict[str, Any] = Field(default_factory=dict)


class BundleSignatureClaims(WireModel):
    """Everything the pilot's Ed25519 signature covers."""

    sha256: str = Field(pattern=SHA256_PATTERN)
    manifest: BundleManifest
    version: int = Field(ge=1)
    org_id: Id
    expires_at: UtcDatetime


def signing_payload(claims: BundleSignatureClaims) -> bytes:
    """The canonical bytes both sides sign and verify."""
    payload = claims.model_dump(mode="json")
    manifest = payload.get("manifest")
    if isinstance(manifest, dict) and manifest.get("parameters_schema") is None:
        manifest.pop("parameters_schema", None)
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode(
        "ascii"
    )


class BundleSignature(WireModel):
    claims: BundleSignatureClaims
    signature: str = Field(description="base64 of the 64-byte Ed25519 signature")
    key_fingerprint: str


def key_fingerprint(public_key_b64: str) -> str:
    """SHA256:<base64> of the raw 32-byte Ed25519 public key, like OpenSSH prints."""
    raw = base64.b64decode(public_key_b64, validate=True)
    if len(raw) != 32:
        raise ValueError("an Ed25519 public key is 32 bytes")
    digest = base64.b64encode(hashlib.sha256(raw).digest()).decode("ascii").rstrip("=")
    return f"SHA256:{digest}"


def pilot_key_rotation_payload(org_id: Id, new_public_key: str, issued_at: UtcDatetime) -> bytes:
    """Canonical bytes the previous pinned pilot key signs to authorise a replacement key."""
    return json.dumps(
        {
            "org_id": str(org_id),
            "new_public_key": new_public_key,
            "issued_at": issued_at.isoformat(),
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


class PilotKey(WireModel):
    public_key: str = Field(description="base64 of the raw 32-byte Ed25519 public key")
    fingerprint: str


class LimitsEnforced(WireModel):
    memory: bool = False
    cpus: bool = False
    pids: bool = False
    timeout: bool = False
    output: bool = False


class SandboxStatus(WireModel):
    """The ``sandbox`` block of a heartbeat."""

    status: SandboxState
    podman_version: str | None = None
    image_digest: str | None = None
    limits_enforced: LimitsEnforced = Field(default_factory=LimitsEnforced)
    pinned_key_fingerprint: str | None = None
    has_browser: bool = False


class SandboxSummary(WireModel):
    """The ``sandbox`` block of an attempt result."""

    exit_code: int | None = None
    killed_by_limit: str | None = None
    refused_connections: int = Field(default=0, ge=0)
    refused_hosts: list[str] = Field(default_factory=list, max_length=50)
