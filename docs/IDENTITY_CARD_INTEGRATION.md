# Identity card integration (source candidate; not yet released)

1. Obtain explicit institutional approval for identity:write and identity:read on a production integration. Configure the institution's Connect/hybrid identity intake and approved academic coverage.
2. Synchronize official student records through the existing students:upsert flow; reconcile and verify the current academic membership with the institution. Do not infer official identity from email or names alone.
3. Submit one student photograph, using a stable external_id, matric_number, academic_session, and mapped academic codes. Read the actual photo on the trusted partner backend; no arbitrary URL import. Maximum 4 MiB JPEG/PNG/WebP, 240x320 minimum, 4000x4000 maximum. Do not include credentials or unrelated health data. The optional blood_group and holder_phone fields may be sent only where the institution policy explicitly permits them, with optional_disclosure=true and the person's authorized disclosure. Never infer blood group.
4. Save a random idempotency key (16–128 characters) with the source record and photo checksum. Repeat the same submission/key after transient network failures. Use a new key for genuinely new submissions; a pending or approved request must first be reconciled by authorized staff.
5. Poll request_id with identity:read. Review, processing and issuance are separate states; submission is not issuance. Respect 429 and exponential backoff, and never retry permanent validation/permission failures unchanged.
6. No public student PII or image responses. Never place the photo in logs, traces, analytics, browser/mobile credentials, or third-party AI calls.

PHP: submitIdentityCardRequest($identity, $photoBytes, $idempotencyKey), getIdentityCardRequest($requestId).
TypeScript: submitIdentityCardRequest(identity, photoUint8Array, idempotencyKey), getIdentityCardRequest(requestId).
Python: submit_identity_card_request(identity, photo_bytes, idempotency_key=key), get_identity_card_request(request_id).

Use existing SDK clients and server-side authentication. New methods are additive; existing v1 contracts remain. Publish tagged packages only after Web API and SDK regression acceptance. No package publication or production approval is asserted by this commit.

### Signed status notification
The institution may configure one operator-approved HTTPS callback for its production Connect integration. Events are limited to that integration's submitted requests. The event type is `identity.request.status`, the stable event ID is `identity:<request_id>:<status>`, and data contains only request_id and status. The server sends X-PrymeStudy-Timestamp (Unix seconds), X-PrymeStudy-Signature (sha256= followed by hexadecimal HMAC-SHA256 of timestamp + "." + exact raw request body), X-PrymeStudy-Event, and X-PrymeStudy-Delivery. Verify with the issued webhook secret in constant time, reject timestamps outside a short clock tolerance (for example five minutes), and deduplicate the event ID in durable storage. Acknowledge with 2xx after durable handling. Delivery is at least once; do not treat callbacks as authority to issue credentials. Poll for reconciliation. Operators configure an exact public HTTPS hostname allowlist; no redirect or internal network callback is accepted. Rotating a secret disables the old endpoint.
