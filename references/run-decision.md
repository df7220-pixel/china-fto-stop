> Execute commands from the project root.

## 4. Claim-level evaluation — distinguish local closure and project closure

For potentially relevant granted invention/utility model claims, apply claim construction, full coverage and equivalents in China; consult [china-law.md](china-law.md). Compare each material independent claim and any relevant distinct alternatives; inherit limitations for dependents. Do not classify a family by just claim 1. For each element record wording, construed meaning, product evidence, literal/equivalent match, caveat. Use `MATCH`, `MISSING`, `POSSIBLE_EQUIVALENT`, `UNKNOWN`.

**Local stop:** On a decisive, evidenced missing limitation with no reasonable equivalent under the analyzed construction, stop detailed charting that claim and dependents that necessarily inherit it; log limitation/evidence and why equivalence fails. Do not stop reviewing other independent claims, alternative constructions, method/device claims or other patents. When all elements plausibly covered, escalate as blocking/high risk; stop searching for further reasons to call that claim low risk, but offer focused status/validity/license/design-around checks as separately authorized. An uncertain feature or uncertain claim interpretation is not a missing limitation.

Apply legal trigger matrix (case-triggers.md) when warranted: e.g. use-environment, product-by-process, method sequence and multi-actor implementation, OEM, exhaustion/license, closed composition, numeric equivalence, explicit exclusions, SEP, and evidence/burden. Check description-only disclosed alternatives and prosecution/invalidity abandonment for donation and estoppel; do not conflate them. Separately evaluate status, validity and defenses. Never lower infringement risk merely because a patent might be invalidated. Verify CN status from official records when possible; administrative search status can lag; for consequential uncertainty recommend/obtain a register extract through an authorized route. Do not report acquisition of records you have not accessed.

## 5. Stop or continue — explicit gate decision

At each checkpoint emit one of:
- `CONTINUE`: decision-relevant next evidence or query remains, within authorized budget.
- `ASK`: specific material technical fact, permission or interpretation choice needs user input. Continue independent work.
- `STOP_SCOPED`: defined branch/scope has passed all closure criteria; conclusions remain conditional on scope, sources and date.
- `STOP_BLOCKING`: a sufficiently evidenced blocker makes further search unnecessary for the current commercial decision; do not imply all other risk is cleared.
- `STOP_LIMITED`: budget/user stop/tool failure/missing facts prevent full closure; present gaps and conditional conclusions, never equate to low risk.

Use [stop-protocol.md](stop-protocol.md) to determine scope. Record each gate, evidence, outstanding uncertainty, cost/benefit, why stop/continue, what would reopen. Prefer a narrow decision (claim or feature bucket) over prematurely closing the project. A user may accept residual uncertainty explicitly; show which work remains, don't reclassify it as evidence.

## 6. Design patent referral (not part of Technical FTO)

At intake and delivery give a concise notice: “本 Skill 仅分析中国大陆发明、实用新型专利。外观设计专利（含局部外观设计）不在本次检索与比对范围内，建议另行采用以图搜图、多视图视觉相似检索、视觉特征向量检索，并可探索扩散模型辅助的图像表征或检索查询扩展；图像方法通常比纯文字描述更契合外观检索任务，但检索性能取决于数据、模型及验证，扩散模型并非必然优于其他视觉模型。最终应以真实授权图片/照片、实际产品外观及法律标准人工复核，不能用模型相似度代替法律结论。” Only refer; do not run a design-patent search or demand design views as part of the technical gates. Read the referral in china-law.md if the user requests more detail. Technical drawings, figures and images remain valid evidence for technical feature comparison.

## 7. Deliver, resume and monitor

Follow [output.md](output.md). Give the user the decision, blockers, scope, as-of date, legal authority, evidence-linked technical graph, material candidates, claim charts, two independent opinions (coverage risk and validity/defense strength), watchlist, search log, stop record and recommended targeted next steps. For a user who wants a brief answer, summarize and retain an auditable project record. For incomplete work, state exactly what is missing and what was actually performed. For iterative work, preserve state in a local project Markdown/JSON file if available and authorized, or offer it inline for copy; never store customer material in the skill directory.

Reopen if product version, launch date, acts, new evidence, patent status, claim text, new publications or user priorities change. Recheck modified designs against all relevant candidates and rerun newly affected buckets. Require counsel review before treating the output as a final professional FTO opinion.

