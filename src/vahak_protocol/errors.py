"""One error body for every failure. The code is stable; the message is not."""

from enum import Enum
from typing import Any

from pydantic import Field

from vahak_protocol.common import WireModel


class ErrorCode(str, Enum):
    invalid_request = "invalid_request"
    pairing_code_invalid = "pairing_code_invalid"
    unauthorized = "unauthorized"
    device_revoked = "device_revoked"
    usage_limit_reached = "usage_limit_reached"
    not_found = "not_found"
    bundle_not_found = "bundle_not_found"
    conflict = "conflict"
    sandbox_unavailable = "sandbox_unavailable"
    gone = "gone"
    payload_too_large = "payload_too_large"
    deadline_too_soon = "deadline_too_soon"
    protocol_incompatible = "protocol_incompatible"
    rate_limited = "rate_limited"
    internal = "internal"
    storage_unavailable = "storage_unavailable"
    unavailable = "unavailable"


HTTP_STATUS: dict[ErrorCode, int] = {
    ErrorCode.invalid_request: 400,
    ErrorCode.pairing_code_invalid: 400,
    ErrorCode.unauthorized: 401,
    ErrorCode.device_revoked: 403,
    ErrorCode.usage_limit_reached: 403,
    ErrorCode.not_found: 404,
    ErrorCode.bundle_not_found: 404,
    ErrorCode.conflict: 409,
    ErrorCode.sandbox_unavailable: 409,
    ErrorCode.gone: 410,
    ErrorCode.payload_too_large: 413,
    ErrorCode.deadline_too_soon: 422,
    ErrorCode.protocol_incompatible: 426,
    ErrorCode.rate_limited: 429,
    ErrorCode.internal: 500,
    ErrorCode.storage_unavailable: 502,
    ErrorCode.unavailable: 503,
}


class ErrorDetail(WireModel):
    # A str, so a code added by a newer server still parses.
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorBody(WireModel):
    error: ErrorDetail
