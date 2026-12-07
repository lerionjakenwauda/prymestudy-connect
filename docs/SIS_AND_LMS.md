# SIS and LMS integration

Connect is an integration layer, not a mandatory replacement for your existing SIS, LMS or student portal. Keep your source system and synchronize only the data domains your institution has approved.

## Public v1 operations

| Operation | Required scope |
|---|---|
| POST /connect/v1/students:upsert | students:write |
| POST /connect/v1/courses:upsert | courses:write |
| POST /connect/v1/enrollments:upsert | enrollments:write |
| GET /connect/v1/sync-jobs/{jobId} | sync:read |

Other product capabilities, read APIs, attendance, course-offering endpoints and third-party adapters are not part of this published v1 operation list. Do not assume permission or endpoint availability.

## Synchronize student records

Send JSON with an **items** array of 1–500 records. Each student needs a stable external_id, email and academic object containing the institution code. All examples use synthetic data.

```json
{
  "items": [
    {
      "external_id": "sis-student-002918",
      "matric_number": "EXU/2026/001",
      "email": "ada.student@example.edu",
      "first_name": "Ada",
      "last_name": "Student",
      "status": "active",
      "academic": {
        "institution": "EXAMPLE_UNIVERSITY",
        "department": "COMPUTING",
        "programme": "BSC_COMPUTING",
        "level": "300"
      }
    }
  ]
}
```

## Synchronize courses

```json
{
  "items": [
    {
      "external_id": "sis-course-101",
      "code": "CSC101",
      "title": "Introduction to Computing",
      "units": 3,
      "status": "active",
      "academic": {
        "institution": "EXAMPLE_UNIVERSITY",
        "department": "COMPUTING"
      }
    }
  ]
}
```

## Synchronize enrollments

Synchronize the referenced students and courses successfully before submitting their enrollments.

```json
{
  "items": [
    {
      "external_id": "sis-enrollment-001",
      "student_external_id": "sis-student-002918",
      "course_external_id": "sis-course-101",
      "academic_session": "2026/2027",
      "semester": "first",
      "status": "active"
    }
  ]
}
```

Use academic session, semester and mapping values configured for your institution. Never use internal PrymeStudy database IDs.

## Reconcile results

A 202 response means the request was accepted for reconciliation, not that every record succeeded. Inspect job_id, accepted, rejected and errors. Poll the sync-job endpoint using the same integration, with sync:read scope, until completed, partially_failed or failed. Correct rejected records and submit a new logical operation with a fresh idempotency key.

Every mutation requires a stable Idempotency-Key (16–128 characters). Persist it before sending a batch and reuse it with the same payload on retry. Use a new key for materially changed data. Back off on 429 and transient server errors; do not blindly retry validation or authorization errors.

## Data ownership and coverage

Map external academic codes to canonical records before synchronizing. The source system remains authoritative only for approved fields and coverage. Use explicit inactive, dropped or archived statuses as appropriate to each resource rather than assuming destructive deletion. Preserve academic history and audit records. Sandbox and production are separate trust domains.

See [Academic mapping](ACADEMIC_MAPPING.md), [Integration coverage](INTEGRATION_COVERAGE.md), [Errors](ERRORS.md) and the [OpenAPI contract](../openapi/connect-v1.yaml) for precise fields and status values.
