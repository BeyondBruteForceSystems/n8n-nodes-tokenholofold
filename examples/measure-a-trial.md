# Measure a release-check trial

Run the same release check through your current workflow and the TokenHoloFold node. Keep the input revision and permission decision identical. Start with an intact release, a changed release and a withdrawn permission. Decide what each should return before running either workflow.

The trial includes seven days from the first authorised release check and up to 50 distinct checks. A statement read leaves the trial clock untouched. The trial fee is £0 and billing does not start when the trial ends.

1. For each case record a case ID, the SHA-256 identities of the input and permission decision, and the expected outcome. Use the same rows for both workflows.
2. Download the n8n execution or keep its execution reference. Save the returned release decision, file report and proof. For the usual workflow, retain the equivalent decision and file report and its execution reference.
3. Read calls and input/output tokens from actual usage receipts. For money, record the comparable all-in cost for each arm in millionths of a pound, including applicable verification, fallback, running and setup costs. Supply the accounting reference for each amount. Leave unmeasured values empty or null. For time, use the same start and finish point on both sides.
4. Run `python3 compare-trial.py cases.json usual-workflow.json tokenholofold.json`. The result identifies matching cases and gives each metric a measured-pair count. A positive difference means the trial used less. A negative difference means it used more. The full-trial difference stays null for a metric if any predeclared case lacks comparable evidence.

Each input file contains a JSON array. A case row has `case_id`, `input_sha256`, `permission_sha256` and `expected`. The expected object contains `released` and, for a released result, `report`. Each arm row repeats the three identifiers and adds `execution_ref`, `result`, and the metrics available: `provider_calls`, `input_tokens`, `output_tokens`, `elapsed_ms`, `timing_scope`, `all_in_cost_micro_gbp`, `cost_evidence_ref`. Use the original node response for the trial result. Operator-provided costs are traceable to the cited records and can be reconciled together before discussing paid use.
