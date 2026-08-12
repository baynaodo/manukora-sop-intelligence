# Manukora S&OP Intelligence Automation

Candidate submission for the **AI Automation Engineer Practical Brief**.

This repository contains a working n8n S&OP briefing automation built from the supplied mock data, independent validation of the business math, the final generated executive output, the prompt evolution used during development, and the Part 2 Morning Intelligence Brief architecture.

> **Core design choice:** deterministic code owns the arithmetic and source-data rules; the LLM turns verified metrics into an executive narrative.

## Quick result

The final March 2026 output identifies four actionable replenishment priorities, ranked by monthly revenue opportunity:

| Priority | SKU | Monthly revenue opportunity | Minimum replenishment |
|---|---|---:|---:|
| 1 | MGO 850+ 500g | $26,837.56 | 48 units |
| 2 | MGO 1700+ 100g | $17,997.00 | 260 additional units beyond the confirmed 400 inbound |
| 3 | Bioactive Blend Energy 250g | $15,516.12 | 36 units |
| 4 | Bioactive Blend Recovery 250g | $14,556.36 | 118 units |

The final brief also explicitly addresses March winners and lower-volume sellers. No SKU is labelled as declining because no SKU declines in its valid comparison window.

## Repository structure

```text
n8n/
  manukora_sop_workflow_v4.json
  README.md
data/
  mock_sales_inventory.csv
prompts/
  01_initial_prompt.md
  02_final_prompt.md
output/
  verified_metrics.json
  March_2026_SOP_Executive_Brief.md
  March_2026_SOP_Executive_Brief.html
  March_2026_SOP_Executive_Brief.pdf
  validation_run.txt
validation/
  validate_metrics.py
  test_business_rules.py
docs/
  part2_morning_intelligence_architecture.md
screenshots/
  README.md
```

## Part 1 - How to run

### n8n
1. Import `n8n/manukora_sop_workflow_v4.json`.
2. Select an OpenAI credential in node **06 - Generate Executive Brief**.
3. Execute **01 - Run S&OP Brief**.
4. Verify node **04 - Calculate & Prioritize** reports 12 SKUs and 4 actionable reorders.
5. Download the generated Markdown and styled HTML outputs.
6. The HTML can be opened in Chrome/Edge and exported with **Print -> Save as PDF**.

The n8n workflow embeds the supplied mock CSV so it remains portable and does not depend on a local server path. The same dataset is also committed under `data/` so the source input can be inspected and versioned.

### Independent validation
Python is used only as an independent validation harness, not as a second implementation.

```bash
cd validation
python -m unittest -v test_business_rules.py
```

No third-party Python package is required.

## Deterministic business logic

- M4 is March 2026.
- Current demand baseline = `Shopify_M4 + Amazon_M4`.
- All channel demand draws from one pooled inventory position.
- Revenue opportunity = `Retail_Price_USD x M4 demand`.
- Established SKUs use M1 -> M4 trend.
- Bioactive Blend SKUs use M2 -> M4 trend because they launched mid-January.
- Propolis is a Q2 phase-out exception: monitor stockout risk but do not reorder unless cover falls below 30 days.
- MGO 1700+ 100g uses a three-month cover target.
- `Order_Arrival_Months = 0` means no confirmed order exists.
- Existing inbound orders are consumed against the M4 demand baseline before projected arrival cover is calculated.
- Actionable replenishment candidates are ranked by revenue opportunity, not merely by lowest cover.

### MGO 514+ 500g - explicit judgment, not a hidden threshold

This SKU sits at about 1.99 months of cover versus a 2.0-month target, a four-unit planning gap.

An early AI-assisted implementation introduced a generic materiality rule. During review, that was removed because the practical does not provide a business materiality percentage or unit threshold.

The final workflow therefore does **not** apply a generic `shortfall < N` rule. Instead, this one marginal case is transparently flagged as **WATCH / HOLD** after human review because MOQ, case-pack size and ordering cadence are missing. This is explicitly documented as a judgment call rather than a rule from the source data.

## Prompt evolution and AI use

### First run: validate before AI
The workflow was first executed only through the deterministic calculation/ranking layer. This exposed the inventory metrics and reorder candidates before any model generated narrative.

During early development, an AI-assisted materiality idea (`max(10 units, 5% of target)`) excluded Bioactive Blend Energy because its 36-unit shortfall fell below a 39-unit threshold. Manukora had not supplied that 5% rule, so it was removed. An interim generic 10-unit noise floor was later removed as well during final audit to avoid encoding another unsupported threshold.

### First AI narrative
Once the arithmetic was verified, OpenAI received the verified metrics. The first output was directionally correct but described the calculated shortfalls in a way that could be read as final PO quantities.

### Final instruction stack
The final prompt was tightened to:
- treat calculated shortfalls as **minimum replenishment quantities under the M4 baseline**, not final POs;
- state that the MGO 1700+ 260-unit requirement is additional to its confirmed 400-unit inbound;
- avoid inventing MOQ, case packs, general lead time, ordering cadence or cash constraints;
- explicitly answer **what sold well and what sold poorly**, while distinguishing low volume from deterioration;
- state the MGO 514+ 500g WATCH/HOLD treatment as a transparent human judgment based on missing purchasing constraints.

The exact first and final instruction stacks are preserved under `prompts/`.

## Verification notes

The validation suite checks:
- all 12 SKUs are loaded;
- Shopify + Amazon are pooled correctly;
- revenue opportunity math;
- Bioactive trend starts at M2;
- Propolis phase-out behavior;
- MGO 1700+ additional 260-unit requirement;
- Bioactive Energy 36-unit replenishment;
- MGO 514+ 500g is explicitly WATCH/HOLD rather than hidden behind a generic threshold;
- exactly four actionable reorders remain.

The generated `output/verified_metrics.json` makes the calculation layer inspectable without running OpenAI.

## Output formats

`output/March_2026_SOP_Executive_Brief.md` is the inspectable GitHub-friendly output.

`output/March_2026_SOP_Executive_Brief.html` is the styled executive presentation generated by n8n.

`output/March_2026_SOP_Executive_Brief.pdf` is a browser PDF export of the generated HTML for convenient executive review. The workflow does not require an external PDF service.

## Approach, assumptions and tradeoffs

This is intentionally not a forecasting or purchasing-optimization system. M4 is used as the demand baseline because the practical explicitly requests it. No seasonality, margin, supplier MOQ, case-pack, cash-flow or generalized supplier lead-time data was supplied, so those values are not invented.

Retail revenue opportunity is used rather than contribution margin because the brief defines the prioritization metric that way.

The model does not recompute stock cover or revenue. This reduces hallucination risk and makes the decisions traceable to verified metrics. The tradeoff is that business-policy changes must be updated in the deterministic layer and/or explicit human-reviewed instruction stack rather than being left to free-form model reasoning.

## Part 2 - Morning Intelligence Brief

See `docs/part2_morning_intelligence_architecture.md`.

The architecture covers Shopify + Amazon Selling Partner API, daily signal scoring, top-three selection, timezone/travel handling without passive location tracking, operating-cost expectations, failure modes, retries, stale-source handling, fallback behavior and noise suppression.

## Security

The repository contains only the supplied candidate mock data and generated artifacts. It contains no API keys, credentials, customer data, supplier data or private Manukora data.

## Screenshot

A screenshot or recording is optional in the practical. If included, use a screenshot from the real successful n8n execution rather than a fabricated diagram. See `screenshots/README.md`.

## Suggested commit history

Avoid a single giant commit. Suggested logical history:

1. `chore: add supplied mock dataset and repository structure`
2. `feat: add deterministic S&OP calculations and business rules`
3. `test: add independent validation for S&OP calculations`
4. `feat: add n8n OpenAI executive briefing workflow`
5. `refine: tighten reorder judgment and final AI instructions`
6. `feat: add styled HTML executive output`
7. `docs: add Morning Intelligence architecture and final README`
8. `docs: add final generated outputs and workflow screenshot`
