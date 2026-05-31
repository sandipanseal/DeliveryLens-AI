# Integration guide

## Jira Cloud REST

The live adapter is implemented in `backend/app/integrations/jira.py`.

Required environment variables:

```text
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=you@example.com
JIRA_API_TOKEN=...
JIRA_WEBHOOK_SECRET=...
```

The sync endpoint calls Jira Cloud REST API v3:

```http
POST /api/integrations/jira/sync
```

The webhook endpoint accepts an HMAC signature from a relay:

```http
POST /api/webhooks/jira
X-DeliveryLens-Signature: sha256=<hex digest>
```

## GitLab GraphQL and webhooks

The live adapter is implemented in `backend/app/integrations/gitlab.py`.

Required environment variables:

```text
GITLAB_BASE_URL=https://gitlab.com
GITLAB_TOKEN=...
GITLAB_PROJECT_FULL_PATH=your-group/your-project
GITLAB_WEBHOOK_SECRET=...
```

Inspect the query without credentials:

```http
GET /api/integrations/gitlab/sample-query
```

Run a live query:

```http
POST /api/integrations/gitlab/sync
```

Receive a project webhook:

```http
POST /api/webhooks/gitlab
X-Gitlab-Token: <secret>
```

## Guarded Text2SQL

The local compiler is implemented in `backend/app/text2sql.py`. It recognizes a small
set of delivery questions and maps each one to an allowlisted SQL template.

```http
POST /api/query
Content-Type: application/json

{"question":"Which tickets waited longest for review?"}
```

The API returns:

- The matched intent
- The read-only Athena SQL template
- The result rows
- The active guardrails

Arbitrary generated SQL is rejected. For AWS, run templates through the provisioned
Athena workgroup and grant the executor read-only access to curated views.

