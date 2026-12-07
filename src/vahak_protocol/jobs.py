"""The next-attempt request, the grant, the attempt result and the heartbeat."""

from enum import Enum

from pydantic import Field

from vahak_protocol.common import (
    AttemptKind,
    Id,
    Network,
    PurgeMode,
    RateRule,
    UtcDatetime,
    WireModel,
)
from vahak_protocol.sandbox import BundleRef, SandboxStatus, SandboxSummary
from vahak_protocol.sync import PageRecord

# A 204 has no body, so the retry delay travels in a header.
RETRY_AFTER_MS_HEADER = "X-Vahak-Retry-After-Ms"
MAX_LEASE_SIZE = 10
MAX_EXTRACTED_ENDPOINTS = 5000

# Result errors with a fixed meaning. A "blocked" result with one of these is
# voided: recorded as aborted and not billed.
ERROR_BLOCKED_BY_ROBOTS = "blocked_by_robots"
ERROR_BLOCKED_BY_OWNER = "blocked_by_owner"
# robots.txt could not be read, so the endpoint was not requested. It can be tried later.
ERROR_ROBOTS_UNAVAILABLE = "robots_unavailable"
# The device's sandbox failed its own check, so nothing was run. Not billed, and the endpoint
# stays pending for a device whose sandbox works.
ERROR_SANDBOX_UNSAFE = "sandbox_unsafe"
VOIDING_ERRORS = (
    ERROR_BLOCKED_BY_ROBOTS,
    ERROR_BLOCKED_BY_OWNER,
    ERROR_ROBOTS_UNAVAILABLE,
    ERROR_SANDBOX_UNSAFE,
)
ERROR_BUNDLE_REJECTED = "bundle_rejected"
ERROR_EXTRA_NAVIGATION = "extra_navigation"


class NextAttemptRequest(WireModel):
    """POST /v1/attempts/next"""

    job_id: Id | None = None
    # The Crawl-delay of the host this device was last granted.
    crawl_delay_s: float | None = Field(default=None, ge=0, le=3600)
    proxy_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{1,64}$")
    lease_size: int | None = Field(default=None, ge=1, le=MAX_LEASE_SIZE)


class GrantAttempt(WireModel):
    id: Id
    number: int = Field(ge=1)
    retry_of: Id | None = None


class GrantJob(WireModel):
    id: Id
    instruction_version: int | None = None


class GrantSource(WireModel):
    id: Id
    name: str
    base_url: str


class LeaseAttempt(WireModel):
    attempt: GrantAttempt
    endpoint: str
    wait_ms: int = Field(ge=0)
    valid_for_ms: int = Field(ge=0)


class Grant(WireModel):
    attempt: GrantAttempt
    job: GrantJob
    endpoint: str
    source: GrantSource
    instruction: BundleRef | None = None
    rate_rules: list[RateRule] = Field(default_factory=list)
    wait_ms: int = Field(ge=0)
    valid_for_ms: int = Field(ge=0)
    resumed: bool = False
    lease_attempts: list[LeaseAttempt] | None = None


class ResultStatus(str, Enum):
    succeeded = "succeeded"
    failed = "failed"
    aborted = "aborted"
    blocked = "blocked"


class Signal(str, Enum):
    rate_limited = "rate_limited"
    blocked = "blocked"


class AttemptResultRequest(WireModel):
    """POST /v1/attempts/{id}/result"""

    status: ResultStatus
    http_status: int | None = Field(default=None, ge=100, le=599)
    error: str | None = Field(default=None, max_length=500)
    final_url: str | None = Field(default=None, max_length=2048)
    retry_after_s: int | None = Field(default=None, ge=0)
    signal: Signal | None = None
    duration_ms: int | None = Field(default=None, ge=0)
    page: PageRecord | None = None
    extracted_endpoints: list[str] = Field(default_factory=list, max_length=MAX_EXTRACTED_ENDPOINTS)
    kind: AttemptKind | None = None
    navigations_seen: int | None = Field(default=None, ge=0)
    bytes_in: int | None = Field(default=None, ge=0)
    bytes_out: int | None = Field(default=None, ge=0)
    sandbox: SandboxSummary | None = None


class AttemptResultResponse(WireModel):
    page_id: Id | None = None
    want_content: bool = False


class HeartbeatRequest(WireModel):
    """POST /v1/heartbeat"""

    at: UtcDatetime
    cpu_percent: float = Field(ge=0)
    ram_percent: float = Field(ge=0, le=100)
    active_attempt_id: Id | None = None
    paused: bool | None = None
    purge_mode: PurgeMode | None = None
    disk_free_bytes: int | None = Field(default=None, ge=0)
    network: Network | None = None
    sandbox: SandboxStatus | None = None


class HeartbeatResponse(WireModel):
    server_time: UtcDatetime
    paused: bool | None = None
