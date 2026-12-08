"""The SSE stream and its command envelope."""

from enum import Enum
from typing import Any

from pydantic import Field

from vahak_protocol.common import Id, RateRule, Scope, UtcDatetime, WireModel
from vahak_protocol.pairing import ProtocolRange


class EventName(str, Enum):
    hello = "hello"
    command = "command"
    job_available = "job_available"
    source_state = "source_state"


class Hello(WireModel):
    server_time: UtcDatetime
    protocol: ProtocolRange
    heartbeat_interval_s: int = Field(ge=1)
    ping_interval_s: int = Field(ge=1)


class HostCondition(str, Enum):
    healthy = "healthy"
    backing_off = "backing_off"
    blocked = "blocked"
    unknown = "unknown"

    @classmethod
    def _missing_(cls, value: object) -> "HostCondition":
        return cls.unknown


class HostState(WireModel):
    scope: Scope
    name: str
    state: HostCondition
    backoff_until: UtcDatetime | None = None


class SourceState(WireModel):
    source_id: Id
    rate_rules: list[RateRule]
    hosts: list[HostState]
    updated_at: UtcDatetime


class Command(WireModel):
    # A str, so an unknown command can be acked as failed with "unsupported".
    id: Id
    type: str
    issued_at: UtcDatetime
    expires_at: UtcDatetime
    payload: dict[str, Any] = Field(default_factory=dict)


class PausePayload(WireModel):
    pass


class ResumePayload(WireModel):
    pass


class AbortReason(str, Enum):
    admin = "admin"
    rerouted = "rerouted"
    unknown = "unknown"

    @classmethod
    def _missing_(cls, value: object) -> "AbortReason":
        return cls.unknown


class AbortPayload(WireModel):
    attempt_id: Id
    reason: AbortReason


class RotatePilotKeyPayload(WireModel):
    new_public_key: str
    signature: str
    issued_at: UtcDatetime


class AckStatus(str, Enum):
    received = "received"
    completed = "completed"
    failed = "failed"


class CommandAckRequest(WireModel):
    """POST /v1/commands/{id}/ack, answered with 204."""

    status: AckStatus
    detail: str | None = Field(default=None, max_length=500)
