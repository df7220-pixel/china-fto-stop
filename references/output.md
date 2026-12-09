# Portable project state and FTO deliverables

## 1. Project state in Markdown or JSON
Store project data in user-authorized project location, not in the skill. Keep versions, evidence IDs, source and dates. If no file support use a plain inline handoff; no external persistence without authorization.

- Scope and configuration: use intake.md. Record actually available/needed/used modality and domain tools, missing evidence, fallback and verification limits per model-capabilities.md.
- Feature ledger: ID, product evidence link/anchor, relation and certainty, open question IDs, version.
- Query ledger per bucket: QID, relation(s)/feature(s), patent type, provider, exact query/fields/filters, independent strategy key, timestamp, results total, inspected set/range, pagination/truncation, material discoveries and related patent IDs, source reference, cost, diagnostics.
- Candidate ledger: CN application/publication/grant IDs, effective claim version, product version, current status and date source, candidate claims (not just claim 1), family/divisionals/double filings, risk disposition, unresolved questions, next step. Maintain a separate actor/act/location/time matrix (OEM, suppliers, users, process steps) and licensing evidence.
- Claim chart: claim no/version, limitation exact Chinese words, construction, product evidence, literal/equivalent conclusion, confidence/gaps, reason for decisive exclusion.
- Separate validity/defense worksheet: statutory ground, comparison document evidence and date, official decision history, actual unresolved legal issue, procedural bar, strength (substantiated / plausible / weak / unassessed).
- Question ledger: ID, user question and options, answer/evidence, product version, impacted bucket/claim, materiality and follow-up.
- Stop log: time, gate, scope, action state, supporting evidence, hard gaps, quiet rounds, remaining action and expected value, reopen trigger, user decision if any.

## 2. Optional checker input format
The following example is fictional and represents a screened bucket, not patent data. Use valid JSON, no comments.
```json
{
  "depth": "standard",
  "quiet_rounds": 2,
  "known_scope": true,
  "coverage_complete": true,
  "buckets": [
    {
      "id":"B-01", "material":true,
      "coverage_note":"CN invention and utility model claims only; design excluded and unassessed",
      "covered_patent_types":["invention","utility_model"],
      "coverage_audit":"known item checked, broad-claim path and low-rank audit; fictional",
      "unresolved_coverage_gaps":[],
      "unreviewed_material_candidates":[],
      "rounds":[
        {"id":"Q-01","evidence_ref":"fictional-ledger/Q-01","result_count":10,"reviewed_count":10,"strategy":"claim-keywords","executed":true,"source":"authorized index","query":"SYNONYM A AND B","reviewed":true,"truncated":false,"material_discovery":true},
        {"id":"Q-02","evidence_ref":"fictional-ledger/Q-02","result_count":10,"reviewed_count":10,"strategy":"classification-relation","executed":true,"source":"authorized index","query":"IPC example plus relation","reviewed":true,"truncated":false,"material_discovery":false},
        {"id":"Q-03","evidence_ref":"fictional-ledger/Q-03","result_count":10,"reviewed_count":10,"strategy":"citation-family","executed":true,"source":"authorized index","query":"forward/backward cited CN candidates","reviewed":true,"truncated":false,"material_discovery":false}
      ]
    }
  ]
}
```
Do not mark review true for results only glanced at or missing fields; review can use justified triage if plausible material cases evaluated. Different strategy names must reflect actually independent discovery routes, not renamed duplicates. No claim of completeness on PASS alone. The checker treats an invalid recent round or duplicate strategy-query as not quiet and resets streak; record corrective execution.

## 3. Report template
1. Decision summary: jurisdiction/as of, products/variants/acts, explicit conclusion and limitations; state whether completed scoped FTO, screening, blocked or limited. No absolute guarantee. Always state “本次仅评估中国大陆发明、实用新型专利，不涵盖外观设计专利（含局部外观设计），其风险未评估。” Give separate visual search/diffusion-assisted referral per SKILL.md; a technical STOP_SCOPED never clears appearance risk.
2. Scope and methodology: patent types, providers/coverage, model/harness modality capabilities, evidence limitations, filters, search strategy, configurations, exclusion reasoning and unknowns.
3. Feature graph / diagram or relational table; show evidence and relevant coupling.
4. Candidate risk matrix:
| CN application/grant | current text/status/date source | claim & product version | technical coverage risk | actor/act/license/enforceability | stability/defense | commercial impact | key reason / action |
Technical coverage risk: HIGH (all limitations plausibly met under assessed construction), MEDIUM (material plausible interpretation/equivalence issue), LOW (strong evidence of noncoverage), UNKNOWN (incomplete evidence prevents classification). This axis is not changed by expiry, license, possible invalidity or a supplier contract. Separately report verified/enforceability-uncertain/pending/terminated status, actual acts and actors, authorization and defense, and commercial impact (launch blocker, conditional, mitigation, monitor). Use watchlist for pending/unverified grants rather than declaring enforceable. Past acts and future launch dates may differ. Project risk aggregates unresolved high-impact elements, not averaging.
Validity/defense: confirmed legally operative outcome, substantiated potential ground, plausible/unresolved, weak, not assessed. Do not calculate risk by subtracting invalidity.
5. Claim charts for material invention and utility model claims, mitigation and recheck. Do not include design patent comparisons.
6. Queries/evidence log, pending patent watchlist, official verification gaps, residual risk.
7. When-to-stop record: gate status, stop type, local/project scope, effort, decision-relevant follow-ups and reopening triggers; counsel review and date.
For a short response show summary plus the 4–6 most material open questions and action options. For a Word/Excel/Markdown request use portable tables with exact evidence anchors. Never create a signature or claim formal counsel opinion on behalf of user without review.
