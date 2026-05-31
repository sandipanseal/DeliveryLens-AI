# Public API quick reference

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Health check and bootstrap-data status |
| `GET` | `/api/dashboard` | Metrics, ROI, diagnoses, approvals and connector status |
| `GET` | `/api/tickets` | Derived ticket-level metric rows |
| `POST` | `/api/query` | Guarded natural-language analytics query |
| `POST` | `/api/recommendations/{id}/review` | Approve or reject one recommendation |
| `GET` | `/api/integrations/gitlab/sample-query` | Inspect the GitLab GraphQL query |
| `POST` | `/api/integrations/gitlab/sync` | Run GitLab live sync when configured |
| `POST` | `/api/integrations/jira/sync` | Run Jira live sync when configured |
| `POST` | `/api/webhooks/gitlab` | Receive secret-token-authenticated GitLab webhook |
| `POST` | `/api/webhooks/jira` | Receive relay-signed Jira webhook |

Interactive OpenAPI documentation is available locally:

```text
http://localhost:8000/docs
```
