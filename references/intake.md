# Input and adaptive questioning

## A. Accept these inputs
Any combination of natural language, engineering drawings/photos/drawings with dimensions, BOM, CAD, process recipe, flowcharts, software architecture/dataflow, sample test results, prior patents and user-supplied search exports. Preserve originals and cite file/page/figure/part number. Extract visible vs inferred details separately. Do not invent unseen internal features based on product photos.

Check modality availability and evidence quality per model-capabilities.md; record observed vs inferred, actual access, page/figure locator and any required alternate extraction.

Minimal human input template (ask in batches, not as a long mandatory questionnaire):
- Product name, version, intended use, life cycle and target launch/date of assessment.
- Where/when and which acts in mainland China: manufacture (including OEM/ODM), use, offer for sale, sale, import; product vs method; supplier/customer/terminal-user roles; each method step and execution place; past/ongoing/planned acts, optional variants. Ask inventor/own patent is not a clearance, licensed suppliers and contract scope, standards/SEP if relevant.
- Core purpose and operating principle; physical subsystems/components, steps, input/output, relations, materials, tolerances and measurements. Technical images may establish structure and relationships. Do not require visual design views for this technical-only scope.
- Which features are already fixed? Which can change? What commercial function or cost cannot be compromised?
- Existing patent numbers, competitor products, documents, and authorized sources.
- Optional depth, maximum paid expenditure, max time/queries, strictness, update period, confidential fields.

Machine-friendly interchange form (all unknown values explicitly null or empty; JSON also works without file support):
```json
{
  "project_id": "FTO-CN-001",
  "jurisdiction": "CN-mainland",
  "as_of": null,
  "product": {"name": null, "version": null, "purpose": null, "variants": []},
  "acts": [], "actor_act_location_time":[], "authorizations":[], "standards":[], "scope": {"invention": true, "utility_model": true, "design": "excluded_unassessed", "method": "assess"},
  "facts": [{"id":"F-01","description":"","evidence":null,"certainty":"UNKNOWN","fixed":null}],
  "relations": [{"id":"R-01","from":["F-01"],"to":[],"kind":"mechanical|chemical|sequence|dataflow|feedback|constraint|other","effect":null,"evidence":null,"coupling":"UNKNOWN"}],
  "constraints": [], "patents_supplied": [],
  "data": {"mode":"free-first","approved_providers":[],"disclosure":"minimal-sanitized","paid_budget_cny":0},
  "settings":{"depth":"standard","quiet_rounds":2,"question_batch_max":4,"max_time_minutes":null,"max_queries":null},
  "capabilities":{"text_core":null,"document_vision_ocr":null,"engineering_vision":null,"domain_tools":null,"missing_material_evidence":[]},
  "unknowns":[]
}
```
Confirm the technical-only scope and provide the design referral notice at intake; appearance is excluded even if user selects deep analysis. Use stable IDs for facts, evidence, relations, queries, candidate claims and questions; no real customer data required in a template. Prefer structured format for resume and read/write; allow Markdown equivalent.

## B. Build a feature and relationship graph
Each node has a technical noun/action, function, structure/material/parameter, source and certainty. Each edge has relation type (coupling/geometry/conditional/sequence/feedback/reaction/containment/flow), direction and evidence; retain joint effects and competing interpretations. Do not conflate claim drafting with product facts. Technical decompositions are search hypotheses, not claim limitations.

### Synergy classification
COUPLED: concrete evidence of mutual dependence/constraint or shared operating mechanism with a joint effect; explain why treating A and B independently drops a meaningful relation. Example: spring also physically guides a latch via a specified geometry; the effect is jointly governed by spring geometry and slot relation.
INDEPENDENT: each module's operation and result are independent at relevant granularity; aggregation alone is insufficient. Example: separate sentiment and summarization outputs displayed side by side without feedback or shared optimization.
UNKNOWN: no evidence of relation or effects, incomplete drawings, alternative causal accounts. Search both combined and split hypotheses until material uncertainty resolves or report limitation.
Use explicit evidence fields (drawing, teardown, user confirmation, technical description, test). Counterfactual questions: if A removed/changed, what changes in B's operation or shared result? An answer is not proof of novelty or non-obviousness. Stop expanding when another split adds no distinct claim hypothesis, query or comparison; retain traceable structure. If a discovered patent introduces a missing relationship, reopen.

## C. Question loop (mandatory after material discoveries)
1. Initial checkpoint: ask only questions necessary to start meaningful search; allow user to provide file or answer unknown. Do not ask for information visible in supplied materials.
2. Search checkpoint: extract patent claim limitation that could alter coverage or query. Ask e.g. “CN… claim 1 specifies spring enters the guide slot and guides the latch. In your revision, does the spring itself constrain lateral movement, or is there a separate guide rail?” Options: spring / separate rail / both / unknown; request drawing ID if available. Explain effect on search/classification.
3. Order questions by blocking potential, uncertainty reduction, ease of answer and impact on design. Max 3–5 per batch by default. Pair each question with why it matters and which claim or relationship depends on it; accept a free answer, no forced binary.
4. Update facts/relations/variants, version and assumption log. Record unresolved questions, do not treat silence as confirmation. Search independent subassemblies while waiting; if user cannot answer, analyze alternative scenarios and identify test/measurement needed.
5. If new evidence shows unknown property could determine an otherwise high-risk claim, reopen that specific branch. If answer would not change search, infringement, validity or design-around decision, stop questioning on that point. Do not ask endless generic questions or keep questioning when user explicitly stops.

Example checkpoint (UI-agnostic):
| ID | Question | Why | Evidence wanted | Choices |
|---|---|---|---|---|
| Q-04 | 是否有反馈信号改变前一模块？ | R-03是否协同；CN候选权1 | 数据流图/固件逻辑 | 有/无/未知 |
| Q-05 | 该范围是总固体还是仅有指定组分？ | wt%边界及比对 | 计量记录、方法 | 总固体/指定组分/其他/未知 |

Do not disclose proprietary full drawings, recipes, client names or credentials to external tools without authorization. Sanitized query features may still be sensitive; ask for permission if material disclosure is necessary.
