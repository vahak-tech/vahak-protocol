"""Pairing and token rotation."""

from typing import Literal

from pydantic import Field

from vahak_protocol.common import Id, Network, PurgeMode, WireModel
from vahak_protocol.sandbox import PilotKey

# Upper and lower case letters and digits, without the look-alikes 0 O o 1 l I.
PAIRING_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"
PAIRING_CODE_LENGTH = 8
DEVICE_TOKEN_PREFIX = "vhn_"


class Owner(WireModel):
    name: str | None = Field(default=None, max_length=200)
    contact: str | None = Field(default=None, max_length=320)
    note: str | None = Field(default=None, max_length=1000)


class DeviceIdentity(WireModel):
    protocol_version: str = Field(max_length=16)
    device_name: str = Field(min_length=1, max_length=100)
    vahan_version: str = Field(max_length=50)
    platform: str = Field(max_length=100)


class PairingRequestRequest(DeviceIdentity):
    """POST /v1/pairing/requests"""

    owner: Owner | None = None


class PairingRequestResponse(WireModel):
    """The code is never returned here: none exists until the admin approves."""

    pairing_request_id: Id
    status: Literal["pending_approval"] = "pending_approval"


class PairingCompleteRequest(DeviceIdentity):
    """POST /v1/pairing/complete"""

    code: str = Field(min_length=1, max_length=32)
    network: Network | None = None
    purge_mode: PurgeMode | None = None


class ProtocolRange(WireModel):
    min: str
    max: str


class ServerBlock(WireModel):
    heartbeat_interval_s: int = Field(ge=1)
    protocol: ProtocolRange
    # Needed to check the organisation a bundle signature names.
    org_id: Id


class PairingCompleteResponse(WireModel):
    device_id: Id
    token: str
    server: ServerBlock
    pilot_key: PilotKey | None = None


class TokenRotateResponse(WireModel):
    """POST /v1/token/rotate. The old token stays valid for 5 minutes."""

    token: str
