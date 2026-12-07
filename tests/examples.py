from datetime import datetime, timezone
from uuid import UUID

from vahak_protocol import common, errors, events, jobs, pairing, purge, relay, sandbox, sync


def uid(n: int) -> UUID:
    return UUID(f"019a0000-0000-7000-8000-{n:012d}")


AT = datetime(2026, 11, 28, 12, 0, 0, tzinfo=timezone.utc)
LATER = datetime(2026, 11, 28, 12, 10, 0, tzinfo=timezone.utc)
SHA = "a" * 64
KEY = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8="
FINGERPRINT = sandbox.key_fingerprint(KEY)

rule = common.RateRule(
    scope="host", name="quotes.toscrape.com", min_interval_ms=2000, max_concurrency=1
)
network = common.Network(local_ip="192.168.1.20", public_ip="203.0.113.7")
limits = sandbox.BundleLimits(
    memory_mb=512, cpus=1.0, pids=128, timeout_s=60, output_bytes=10_000_000
)
manifest = sandbox.BundleManifest(
    entrypoint="main.py",
    python_version="3.12",
    allowed_hosts=["quotes.toscrape.com"],
    limits=limits,
)
claims = sandbox.BundleSignatureClaims(
    sha256=SHA, manifest=manifest, version=1, org_id=uid(1), expires_at=LATER
)
bundle_ref = sandbox.BundleRef(
    bundle_id=uid(2), sha256=SHA, version=1, entrypoint="main.py", params={"limit": 10}
)
pilot_key = sandbox.PilotKey(public_key=KEY, fingerprint=FINGERPRINT)
enforced = sandbox.LimitsEnforced(memory=True, cpus=True, pids=True, timeout=True, output=True)
sandbox_status = sandbox.SandboxStatus(
    status="ok",
    podman_version="5.2.0",
    image_digest=f"sha256:{SHA}",
    limits_enforced=enforced,
    pinned_key_fingerprint=FINGERPRINT,
)
summary = sandbox.SandboxSummary(exit_code=0, refused_connections=1, refused_hosts=["example.org"])
protocol_range = pairing.ProtocolRange(min="2.0", max="2.0")
server_block = pairing.ServerBlock(heartbeat_interval_s=15, protocol=protocol_range, org_id=uid(1))
owner = pairing.Owner(name="Asha", contact="asha@example.com", note="spare laptop")
identity = dict(
    protocol_version="2.0", device_name="old-laptop", vahan_version="0.1.0", platform="Linux-x86_64"
)
page = sync.PageRecord(
    uid=str(uid(3)),
    url="https://quotes.toscrape.com/",
    final_url="https://quotes.toscrape.com/",
    http_status=200,
    fetched_at=AT,
    content_hash=f"sha256:{SHA}",
    size_bytes=11000,
)
grant_attempt = jobs.GrantAttempt(id=uid(4), number=1)
lease = jobs.LeaseAttempt(
    attempt=grant_attempt,
    endpoint="https://quotes.toscrape.com/page/2/",
    wait_ms=2000,
    valid_for_ms=62000,
)
grant_job = jobs.GrantJob(id=uid(5), instruction_version=1)
grant_source = jobs.GrantSource(id=uid(6), name="Quotes", base_url="https://quotes.toscrape.com/")
host_state = events.HostState(
    scope="host", name="quotes.toscrape.com", state="backing_off", backoff_until=LATER
)
error_detail = errors.ErrorDetail(
    code="conflict", message="The attempt is not running.", details={"state": "lost"}
)

push_item = relay.PushPageItem(page_id=uid(3), client_uid=str(uid(3)))
EXAMPLES = [
    rule,
    network,
    error_detail,
    errors.ErrorBody(error=error_detail),
    limits,
    manifest,
    claims,
    sandbox.BundleSignature(claims=claims, signature="c2ln", key_fingerprint=FINGERPRINT),
    bundle_ref,
    pilot_key,
    enforced,
    sandbox_status,
    summary,
    owner,
    pairing.DeviceIdentity(**identity),
    pairing.PairingRequestRequest(**identity, owner=owner),
    pairing.PairingRequestResponse(pairing_request_id=uid(7)),
    pairing.PairingCompleteRequest(**identity, code="Ab3dEf7h", network=network, purge_mode="off"),
    protocol_range,
    server_block,
    pairing.PairingCompleteResponse(
        device_id=uid(8), token="vhn_example", server=server_block, pilot_key=pilot_key
    ),
    pairing.TokenRotateResponse(token="vhn_example2"),
    events.Hello(
        server_time=AT, protocol=protocol_range, heartbeat_interval_s=15, ping_interval_s=20
    ),
    host_state,
    events.SourceState(source_id=uid(6), rate_rules=[rule], hosts=[host_state], updated_at=AT),
    events.Command(
        id=uid(9),
        type="abort",
        issued_at=AT,
        expires_at=LATER,
        payload={"attempt_id": str(uid(4)), "reason": "admin"},
    ),
    events.PausePayload(),
    events.ResumePayload(),
    events.AbortPayload(attempt_id=uid(4), reason="admin"),
    events.SetProxyPayload(proxy_url=None),
    events.CommandAckRequest(status="completed"),
    page,
    jobs.NextAttemptRequest(crawl_delay_s=5.0),
    grant_attempt,
    grant_job,
    grant_source,
    lease,
    jobs.Grant(
        attempt=grant_attempt,
        job=grant_job,
        endpoint="https://quotes.toscrape.com/",
        source=grant_source,
        instruction=bundle_ref,
        rate_rules=[rule],
        wait_ms=0,
        valid_for_ms=60000,
    ),
    jobs.AttemptResultRequest(
        status="succeeded",
        http_status=200,
        final_url="https://quotes.toscrape.com/",
        duration_ms=420,
        page=page,
        kind="fetch",
        navigations_seen=1,
        bytes_in=11000,
        bytes_out=300,
        sandbox=summary,
    ),
    jobs.AttemptResultResponse(page_id=uid(10)),
    jobs.HeartbeatRequest(
        at=AT,
        cpu_percent=12.5,
        ram_percent=48.0,
        active_attempt_id=uid(4),
        paused=False,
        purge_mode="off",
        disk_free_bytes=10_000_000_000,
        network=network,
        sandbox=sandbox_status,
    ),
    jobs.HeartbeatResponse(server_time=AT, paused=False),
    relay.FetchPagePayload(request_id=uid(11), page_id=uid(3), client_uid=str(uid(3))),
    push_item,
    relay.PushPagesPayload(request_id=uid(12), pages=[push_item], delete_after=False),
    relay.RelayUploadResponse(received_bytes=11000, content_hash=f"sha256:{SHA}"),
    relay.PageContentUploadResponse(
        page_id=uid(3), stored_locations=["s3"], deleted_local=False
    ),
    purge.PurgePagesPayload(purge_request_id=uid(13), client_uids=[str(uid(3))]),
    purge.PurgeAckRequest(deleted_uids=[str(uid(3))], missing_uids=[]),
    purge.PurgedLocalNotice(client_uids=[str(uid(3))]),
]
