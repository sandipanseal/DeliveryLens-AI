# Customer onboarding guide

This guide is designed for a 30-minute workspace validation session with an engineering
manager. Start with a sandbox Jira project and a sandbox GitLab project. Do not
connect a production organization during the first walkthrough.

## 1. Define the question

Choose one delivery question:

- Are merge requests waiting too long for an initial review?
- Is blocked work escalating quickly enough?
- Are repeated CI failures consuming meaningful engineering time?
- Which Jira tickets reach deployment without a linked GitLab merge request?

Record the team, sprint window and the hourly-cost assumption used for the ROI estimate.

## 2. Configure Jira

1. Create an API token for a sandbox account.
2. Copy `.env.example` to `.env`.
3. Set `JIRA_BASE_URL`, `JIRA_EMAIL` and `JIRA_API_TOKEN`.
4. Call `POST /api/integrations/jira/sync`.
5. Confirm that recent Jira issues are returned before configuring a webhook.

DeliveryLens expects a signed Jira webhook relay because Jira Cloud webhook delivery
does not attach an application-specific HMAC header. The relay signs the raw body with
`JIRA_WEBHOOK_SECRET` and forwards it as `X-DeliveryLens-Signature: sha256=<digest>`.

## 3. Configure GitLab

1. Create a project access token with the minimum read permissions needed for ingestion.
2. Set `GITLAB_TOKEN` and `GITLAB_PROJECT_FULL_PATH`.
3. Call `POST /api/integrations/gitlab/sync`.
4. Create a GitLab project webhook pointing to `/api/webhooks/gitlab`.
5. Set the same secret in GitLab and `GITLAB_WEBHOOK_SECRET`.

## 4. Review the baseline

Open the dashboard and record:

- Median cycle time
- Review pickup time
- Blocked hours
- CI retry minutes
- Pipeline failure rate
- Percentage of unlinked Jira work

## 5. Approve one intervention

Select one recommendation, document the owner and decide how long the trial should run.
Do not approve multiple process changes simultaneously if you want a useful comparison.

## 6. Measure the outcome

Repeat the dashboard review after the trial period. Review the ROI estimate with its
hourly-cost assumption and the underlying metric changes. Do not describe the estimate
as guaranteed savings.
