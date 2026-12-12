# China FTO · When to Stop

An interactive, evidence-gated freedom-to-operate workflow for mainland China invention and utility model patents. Design patents are expressly out of scope.

Read [the Chinese README](README.md), [SKILL.md](SKILL.md), and the linked references. Load the entire directory in a compatible Agent Skills host, or instruct a file-capable agent to read the skill and references. No specific host or commercial data subscription is mandatory.

The workflow distinguishes scope-limited closure, blocking claims, insufficient evidence, targeted clarification, and continuing search. It models technical features and their relationships, combines independent discovery strategies, retrieves exact original Chinese grant claims, tracks provenance and status, and asks technical questions during search. Similarity scores are candidate-prioritization signals only.

See [free data stack](references/free-data-stack.md), [legal framework](references/china-law.md), [model capability requirements](references/model-capabilities.md), [interaction examples](references/scenario-examples.md), and [stop protocol](references/stop-protocol.md).

Run offline tests from the repository root:
```bash
python scripts/test_regression.py
python scripts/test_free_stack.py
```
36 synthetic/structural tests; no live API credential tests or commercial recall equivalence claim. No real patent corpus or keys included. This is a research and decision-support workflow, not a legal opinion or guarantee of non-infringement. Provider licenses, fees, data currency, and confidentiality must be independently checked.

Original project code and documentation are licensed under the [MIT License](LICENSE). Third-party data, documents, APIs and models remain subject to their own applicable terms.

## Offline review studio 2.4

[Download the HTML file](assets/FTO-Studio.html) and open it locally. The Chinese UI includes a fictional demo, claim-level filtering, a PDF and text reader, impact paths, review history and filtered CSV export. See the [illustrated walkthrough](references/studio-guide.md). Ask the agent for review.json per SKILL.md §8. Optionally run `python scripts/check_review.py review.json` with Python 3.9+. Save submitted reviews as JSON before closing. PDFs and pasted text are not embedded. Review status does not override search gates.

![Claim chart with patent text](references/images/studio-2.png)

### Source text, drawings and exclusion sampling

See the [five illustrated steps](references/p0-guide.md). To enable single-number retrieval from Google Patents, install requests and beautifulsoup4 and run `python scripts/fto_studio.py` from the repository root. Only submit public numbers you may disclose. Verify extracted claims and paragraphs against official records. Image regions and seeded exclusion reviews work offline. Save the project JSON, retain original files separately, and revisit affected decisions. Sampling is not a clearance test.

### Adversarial review, revision comparison and offline handoff

See the [illustrated review guide](references/review-guide.md). Compare stable node IDs across snapshots, document counterarguments and reopen affected findings. Merge named votes from identical copies before second-level review. Project changes retire approvals. SHA-256 detects content mismatches but does not authenticate reviewers. Export a full editable DOCX internal draft, including unresolved items. Check confidentiality and substantive evidence before release.
