"""The wire contract between a Vahan and a Vahak server.

Pydantic models, enums, error codes and PROTOCOL_VERSION. No I/O, no config,
no database models.
"""

from vahak_protocol.version import PROTOCOL_VERSION

__all__ = ["PROTOCOL_VERSION"]
