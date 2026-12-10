import pytest
from examples import claims
from pydantic import ValidationError

from vahak_protocol import PROTOCOL_VERSION
from vahak_protocol.errors import HTTP_STATUS, ErrorCode
from vahak_protocol.events import Command, HostState
from vahak_protocol.jobs import AttemptResultRequest, HeartbeatRequest, HeartbeatResponse
from vahak_protocol.pairing import PAIRING_CODE_ALPHABET
from vahak_protocol.sandbox import SandboxStatus, signing_payload
from vahak_protocol.version import is_compatible, parse_version


def test_version_range():
    assert PROTOCOL_VERSION == "2.1"
    assert is_compatible(PROTOCOL_VERSION, "2.0", "2.1")
    assert is_compatible("2.0", "2.0", "2.1")
    assert is_compatible("2.1", "2.0", "2.3")
    for bad in ("1.0", "3.0", "2.4", "2", "x.y", "", "2.-1"):
        assert not is_compatible(bad, "2.0", "2.3"), bad
    with pytest.raises(ValueError):
        parse_version("2.0.1")


def test_every_error_code_has_a_status():
    assert set(HTTP_STATUS) == set(ErrorCode)
    assert HTTP_STATUS[ErrorCode.protocol_incompatible] == 426


def test_code_alphabet_has_56_unambiguous_characters():
    assert len(set(PAIRING_CODE_ALPHABET)) == len(PAIRING_CODE_ALPHABET) == 56
    assert not set("0Oo1lI") & set(PAIRING_CODE_ALPHABET)


def test_unknown_enum_values_and_command_types_still_parse():
    assert SandboxStatus.model_validate({"status": "new"}).status == "unknown"
    host = HostState.model_validate({"scope": "host", "name": "a.com", "state": "odd"})
    assert host.state == "unknown"
    command = Command.model_validate(
        {
            "id": "019a0000-0000-7000-8000-000000000001",
            "type": "teleport",
            "issued_at": "2026-11-28T00:00:00Z",
            "expires_at": "2026-11-28T00:10:00Z",
        }
    )
    assert command.type == "teleport"


def test_naive_timestamps_are_rejected():
    with pytest.raises(ValidationError):
        HeartbeatResponse(server_time="2026-11-28T12:00:00")


def test_signing_payload_is_canonical_and_covers_every_claim():
    base = signing_payload(claims)
    assert base == signing_payload(type(claims).model_validate_json(claims.model_dump_json()))
    for change in (
        {"version": 2},
        {"sha256": "b" * 64},
        {"org_id": "019a0000-0000-7000-8000-000000000099"},
        {"expires_at": "2027-01-01T00:00:00Z"},
    ):
        altered = type(claims).model_validate(claims.model_dump(mode="json") | change)
        assert signing_payload(altered) != base


def test_optional_paused_and_final_url_default_to_none():
    hb = HeartbeatRequest(at="2026-11-28T12:00:00Z", cpu_percent=1.0, ram_percent=10.0)
    assert hb.paused is None
    assert hb.tags is None
    resp = HeartbeatResponse(server_time="2026-11-28T12:00:00Z")
    assert resp.paused is None
    res = AttemptResultRequest(status="failed")
    assert res.final_url is None
    assert res.logs == []
    sb = SandboxStatus(status="ok")
    assert sb.has_browser is False


def test_parameters_schema_signing_backwards_compatible():
    base = signing_payload(claims)
    assert b"parameters_schema" not in base
    with_schema = type(claims).model_validate(
        claims.model_dump(mode="json")
        | {
            "manifest": claims.manifest.model_dump(mode="json")
            | {"parameters_schema": {"a": {"type": "string"}}}
        }
    )
    signed_with_schema = signing_payload(with_schema)
    assert b"parameters_schema" in signed_with_schema
    assert signed_with_schema != base


def test_attempt_result_logs_bounds():
    ok = AttemptResultRequest(status="succeeded", logs=["hello", "x" * 500])
    assert len(ok.logs) == 2
    with pytest.raises(ValidationError):
        AttemptResultRequest(status="succeeded", logs=["x" * 501])
    with pytest.raises(ValidationError):
        AttemptResultRequest(status="succeeded", logs=["x"] * 101)
