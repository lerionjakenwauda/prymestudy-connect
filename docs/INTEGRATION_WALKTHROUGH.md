# Connect an existing student portal

Keep your existing portal, SIS or LMS. Connect is a server-to-server interface for approved student identity handoffs and academic synchronization. It is not an unrestricted API for every PrymeStudy product.

## 1. Configure the institution integration

In the institutional dashboard, open **Developer & Integrations → PrymeStudy Connect**. Create a sandbox integration for the source system, select its approved academic coverage, configure academic mappings and approved return destinations, and register its public signing key. Record the client ID, key ID, assigned endpoints and approved scopes.

Generate your P-256 key on the partner server using the [getting started guide](GETTING_STARTED.md). Only register the public key. Protect the private key in your secret manager. Production credentials require separate central approval.

## 2. Choose a server SDK

The source is public on GitHub. Registry installation is subject to publication; consult [publishing](PUBLISHING.md). The three server SDKs provide identical v1 operations.

- [PHP / Laravel](../sdk/php/README.md)
- [TypeScript / Node.js](../sdk/typescript/README.md)
- [Python](../sdk/python/README.md)
- [Raw HTTPS](../examples/raw-http/README.md)

## 3. Authenticate

The token endpoint for production is https://auth.prymestudy.com/connect/v1/oauth/token. Sign a new ES256 JWT assertion with your P-256 private key, registered kid, exact token-endpoint audience, short expiration and unique jti. The SDK handles this automatically.

For raw HTTP, set CONNECT_ASSERTION to a newly signed assertion generated on your backend, CLIENT_ID to your registered ID, and SCOPES to the approved space-separated scopes.

```bash
curl --fail-with-body --request POST \
  https://auth.prymestudy.com/connect/v1/oauth/token \
  --header 'Accept: application/json' \
  --data-urlencode 'grant_type=client_credentials' \
  --data-urlencode "client_id=$CLIENT_ID" \
  --data-urlencode "scope=$SCOPES" \
  --data-urlencode 'client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer' \
  --data-urlencode "client_assertion=$CONNECT_ASSERTION"
```

Store the returned access_token only on your server; do not print real tokens in logs or put them in URLs. Use your assigned sandbox endpoint instead when testing.

## 4. Send a student batch

Save the student JSON example from [SIS and LMS](SIS_AND_LMS.md) as students.json. Set ACCESS_TOKEN in trusted server memory and IDEMPOTENCY_KEY to a persisted, unique operation ID (16–128 characters).

```bash
curl --fail-with-body --request POST \
  https://prymestudy.com/connect/v1/students:upsert \
  --header "Authorization: Bearer $ACCESS_TOKEN" \
  --header "Idempotency-Key: $IDEMPOTENCY_KEY" \
  --header 'Content-Type: application/json' \
  --header 'Accept: application/json' \
  --data-binary @students.json
```

Synchronize courses and enrollments in dependency order, using their respective scopes and payload examples. Inspect rejected records before moving on. Use the returned job ID with sync:read:

```bash
curl --fail-with-body \
  "https://prymestudy.com/connect/v1/sync-jobs/$JOB_ID" \
  --header "Authorization: Bearer $ACCESS_TOKEN" \
  --header 'Accept: application/json'
```

## 5. Add a launch button to your existing portal

A logged-in student selects “Open PrymeStudy”. Your backend verifies the student session and derives identity and academic claims from authoritative records, never blindly trusting browser input. Call POST /connect/v1/launches with connect:sso.launch and a fresh persisted idempotency key. Follow the [SSO request example](SSO.md).

Redirect the browser to the returned launch_url exactly as provided. PrymeStudy handles account resolution and verification. Use a new logical launch after expiry; never pass your private key or machine token to the browser.

## 6. Certify and go live

Use synthetic sandbox data. Verify identity linkage, academic mappings, scope and coverage denial, retries, one-time launches and job status. Configure signed webhook verification if required. Obtain central production approval and separate production keys before syncing real records. See [partner certification](PARTNER_CERTIFICATION.md) and [production readiness](PRODUCTION_READINESS.md).

Your existing system remains in place. Introduce approved PrymeStudy capabilities incrementally; availability of additional modules or bespoke adapters must be confirmed separately.
