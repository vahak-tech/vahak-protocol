"""Local device purge commands and deletion confirmations."""

from pydantic import Field

from vahak_protocol.common import Id, WireModel


class PurgePagesPayload(WireModel):
    """Payload of CommandType.purge_pages."""

    purge_request_id: Id
    client_uids: list[str] = Field(min_length=1, max_length=5000)


class PurgeAckRequest(WireModel):
    """POST /v1/purges/{purge_request_id}/ack"""

    deleted_uids: list[str] = Field(default_factory=list, max_length=5000)
    missing_uids: list[str] = Field(default_factory=list, max_length=5000)


class PurgedLocalNotice(WireModel):
    """POST /v1/pages/purged"""

    client_uids: list[str] = Field(min_length=1, max_length=5000)
