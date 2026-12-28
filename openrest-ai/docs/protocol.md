# OpenRest AI validation protocol

## Attribute definitions
| Attribute | Clear positive | Unknown / abstain |
|---|---|---|
| Facility type | Primary facility and context unambiguous | Multiple plausible objects or unclear context |
| Backrest | Seating back support visibly present | Relevant parts occluded or out of frame |
| Armrests | Arm support visibly present | End or dividing supports not visible |
| Shelter | Fixed overhead roof visibly covers seating | Overhead context unavailable; tree shade is not a roof |
| Seat material | Seat surface identifiable | Frame only, mixed cues, low resolution |
| Capacity | Distinct visible seating positions, rough estimate | Undivided or incomplete seating, ambiguous capacity |

Negative findings require relevant context in frame. GPS, access permission, step-free route, wheelchair space, condition, seat height and access hours are not AI-generated. Retain field data and verify. Do not infer occupancy, safety or accessibility certification.

## Evaluation design
1. Sample diverse verified facilities across districts, types, seasons and lighting. Keep all views of one facility in the same partition. Use pilot tuning set separately from final evaluation set.
2. Two reviewers independently annotate before viewing suggestions; resolve disagreements through adjudication and field measurements. Distinguish visible truth from field truth. Unknown truth is excluded from accuracy denominators but report counts and reasons.
3. Record model tag/digest, date, prompt hash, input count, model settings, hardware and runtime; report failures and view disagreement. Compare per-field counts, coverage and exact-match accuracy on known labels. For categorical attributes optionally calculate class-balanced F1 and confusion matrices; for capacity report MAE and tolerance agreement separately. Bootstrap by facility for intervals where sample size permits.
4. Measure time per facility for manual review vs assisted review using randomized or counterbalanced tasks; report error after review, not only speed. Model self-reported visibility is not calibrated confidence. Do not claim improved quality or efficiency until tested.
5. Publish only aggregate non-identifying statistics; raw photos, locations attached to private images, review details and AI suggestions remain private. Human review is mandatory prior to release. Revalidate after changing model/prompt.
