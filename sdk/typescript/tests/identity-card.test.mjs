import test from "node:test";
import assert from "node:assert/strict";
import { generateKeyPairSync } from "node:crypto";
import { ConnectClient } from "../dist/index.js";

test("identity card submit and poll preserve scoped bearer and idempotency", async () => {
  const { privateKey } = generateKeyPairSync("ec", { namedCurve: "prime256v1" });
  const requests = [];
  const original = globalThis.fetch;
  globalThis.fetch = async (url, options) => {
    requests.push({ url: String(url), options });
    const data = requests.length === 1
      ? { access_token: "pct_test", expires_in: 300 }
      : requests.length === 2
      ? { request_id: 17, status: "submitted", replayed: false }
      : { request_id: 17, status: "approved", processing_status: "pending" };
    return new Response(JSON.stringify(data), { status: requests.length === 2 ? 201 : 200 });
  };
  try {
    const client = new ConnectClient({
      clientId: "ps_test", privateKeyPem: privateKey.export({ type: "pkcs8", format: "pem" }),
      keyId: "key_test", tokenEndpoint: "https://auth.prymestudy.com/connect/v1/oauth/token",
      apiBaseUrl: "https://prymestudy.com", scopes: ["identity:write", "identity:read"]
    });
    const payload = { external_id: "student-1", matric_number: "PS/001",
      academic_session: "2026/2027", academic: { institution: "EXAMPLE" } };
    const result = await client.submitIdentityCardRequest(payload, Buffer.from("photo"), "identity_key_123456");
    assert.equal(result.request_id, 17);
    assert.equal((await client.getIdentityCardRequest(17)).status, "approved");
    await assert.rejects(client.submitIdentityCardRequest(payload, new Uint8Array(), "identity_key_123456"), RangeError);
    assert.equal(requests.length, 3);
    assert.equal(new URL(requests[1].url).pathname, "/connect/v1/identity-card-requests");
    const headers = new Headers(requests[1].options.headers);
    assert.equal(headers.get("Idempotency-Key"), "identity_key_123456");
    assert.equal(headers.get("Authorization"), "Bearer pct_test");
    assert.equal(JSON.parse(requests[1].options.body).photo_base64, Buffer.from("photo").toString("base64"));
    assert.equal(new URL(requests[2].url).pathname, "/connect/v1/identity-card-requests/17");
  } finally {
    globalThis.fetch = original;
  }
});
