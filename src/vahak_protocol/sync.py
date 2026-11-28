"""Page records. Content upload and backup status arrive after the deadline."""

from pydantic import Field

from vahak_protocol.common import UtcDatetime, WireModel


class PageRecord(WireModel):
    uid: str = Field(min_length=1, max_length=64)
    url: str = Field(max_length=2048)
    final_url: str | None = Field(default=None, max_length=2048)
    http_status: int | None = Field(default=None, ge=100, le=599)
    error: str | None = Field(default=None, max_length=500)
    fetched_at: UtcDatetime
    content_hash: str | None = Field(default=None, max_length=128)
    size_bytes: int | None = Field(default=None, ge=0)
