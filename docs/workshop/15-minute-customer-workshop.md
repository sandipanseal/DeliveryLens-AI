# DeliveryLens AI: 15-minute customer workshop

## Audience

Engineering manager, platform lead or developer-productivity team.

## 0-3 minutes: frame the problem

- Delivery data is fragmented across Jira and GitLab.
- The objective is to identify one measurable bottleneck.
- The platform recommends an intervention but keeps the decision with the team.

## 3-7 minutes: inspect the dashboard

- Compare median cycle time, review pickup time and blocked time.
- Open the evidence-backed diagnosis.
- Explain why ticket-level evidence matters more than a generic AI summary.

## 7-10 minutes: query the data

Ask:

```text
Which tickets waited longest for review?
```

Show the generated allowlisted SQL and explain the Athena scan-limit guardrail.

## 10-13 minutes: review the recommendation

- Approve or reject the rotating review-owner recommendation.
- Explain the Step Functions callback pattern used in AWS.
- Record the metric that will determine whether the trial helped.

## 13-15 minutes: agree on next steps

- Select a sandbox Jira and GitLab project.
- Choose the baseline and trial windows.
- Record the hourly-cost assumption.
- Schedule a metric review.

