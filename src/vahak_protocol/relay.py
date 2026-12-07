"""Relay and content offload contracts."""

from pydantic import Field

from vahak_protocol.common import Id, WireModel


class FetchPagePayload(WireModel):
    """Payload of CommandType.fetch_page."""

    request_id: Id
    page_id: Id
    client_uid: str = Field(min_length=1, max_length=64)


class PushPageItem(WireModel):
    page_id: Id
    client_uid: str = Field(min_length=1, max_length=64)


class PushPagesPayload(WireModel):
    """Payload of CommandType.push_pages."""

    request_id: Id
    pages: list[PushPageItem] = Field(min_length=1, max_length=1000)
    delete_after: bool = False


class RelayUploadResponse(WireModel):
    """POST /v1/relay/{request_id}"""

    received_bytes: int = Field(ge=0)
    content_hash: str


class PageContentUploadResponse(WireModel):
    """POST /v1/pages/{page_id}/content"""

    page_id: Id
    stored_locations: list[str] = Field(default_factory=list)
    deleted_local: bool = False
