"""Shared types and enums.

Receivers ignore unknown fields and treat unknown enum values as unknown, so a
minor-version gap never breaks parsing.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


class WireModel(BaseModel):
    model_config = ConfigDict(extra="ignore")


def _to_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("timestamp must include a UTC offset")
    return value.astimezone(timezone.utc)


UtcDatetime = Annotated[datetime, AfterValidator(_to_utc)]
Id = UUID


class DeviceStatus(str, Enum):
    pending = "pending"
    paired = "paired"
    revoked = "revoked"


class JobStatus(str, Enum):
    prepared = "prepared"
    queued = "queued"
    running = "running"
    paused = "paused"
    completed = "completed"
    partially_completed = "partially_completed"
    aborted = "aborted"


class TargetStatus(str, Enum):
    pending = "pending"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    ignored = "ignored"
    blocked = "blocked"


class AttemptStatus(str, Enum):
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    aborted = "aborted"
    lost = "lost"


class AttemptKind(str, Enum):
    navigation = "navigation"
    fetch = "fetch"


class Scope(str, Enum):
    registrable_domain = "registrable_domain"
    host = "host"


class StartMode(str, Enum):
    after_endpoints = "after_endpoints"
    as_they_arrive = "as_they_arrive"


class BlockPolicy(str, Enum):
    auto = "auto"
    swap = "swap"
    other_source = "other_source"
    queue = "queue"
    pause = "pause"


class PurgeMode(str, Enum):
    off = "off"
    periodic = "periodic"
    reactive = "reactive"


class StorageMode(str, Enum):
    reactive = "reactive"
    periodic = "periodic"
    one_time = "one_time"


class ExportStatus(str, Enum):
    pending = "pending"
    ready = "ready"
    failed = "failed"


class PurgeStatus(str, Enum):
    pending = "pending"
    completed = "completed"
    partial = "partial"
    failed = "failed"


class CommandType(str, Enum):
    pause = "pause"
    resume = "resume"
    abort = "abort"
    fetch_page = "fetch_page"
    push_pages = "push_pages"
    purge_pages = "purge_pages"
    rotate_pilot_key = "rotate_pilot_key"


class RateRule(WireModel):
    scope: Scope
    name: str = Field(min_length=1, max_length=253)
    min_interval_ms: int = Field(ge=0)
    max_concurrency: int = Field(ge=1)


class Network(WireModel):
    """What a device reports about its own network. Rate limits never use it."""

    local_ip: str | None = Field(default=None, max_length=64)
    public_ip: str | None = Field(default=None, max_length=64)
