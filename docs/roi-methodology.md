# ROI methodology

## Objective

DeliveryLens AI estimates engineering time recovered after one clearly defined
workflow intervention. It does not claim revenue impact or guaranteed financial return.

## Formula

```text
engineering hours saved =
  review wait hours saved
  + blocked hours saved
  + CI retry minutes saved / 60

estimated savings =
  engineering hours saved * hourly engineering cost assumption
```

The hourly cost defaults to `$75` for the bootstrap dataset. Replace it with an
organization-approved assumption when an operational workspace is configured.

## Bootstrap comparison

- `baseline`: a bootstrap sprint with slow reviews, long blocker resolution and repeated
  CI failures
- `current`: a bootstrap sprint after a review-owner and blocker-escalation
  intervention

## Operational data requirements

- A fixed observation window before and after the intervention
- Team-size and sprint-scope notes
- A written statement of known confounders
- Approval from the workspace owner before publishing any results
- An appendix with the raw metric query and timestamp range

## Attribution limits

Do not infer causation from an observational comparison. Report the metric change,
observation window and calculation assumptions together.
