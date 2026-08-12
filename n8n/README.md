# n8n workflow

Import `manukora_sop_workflow_v4.json`.

## Run
1. Import the workflow.
2. Select your own OpenAI credential in **06 - Generate Executive Brief**.
3. Execute **01 - Run S&OP Brief**.
4. In **04 - Calculate & Prioritize**, verify `sku_count = 12` and `reorder_count = 4`.
5. Review the AI narrative in **07 - Finalize Brief**.
6. Download Markdown from **08A - Create Markdown File**.
7. Download the styled HTML from **09 - Create HTML File**.
8. Open the HTML in a browser and use **Print -> Save as PDF** for the executive PDF.

The workflow contains no API key or credential.

## Data portability
The candidate mock dataset is embedded in the n8n input node so the JSON can run immediately after import without a machine-specific filesystem path. The same source data is also stored in `data/mock_sales_inventory.csv` for version control and inspection.

## Decision boundary
Deterministic code calculates all arithmetic and source-data rules. The MGO 514+ 500g four-unit planning gap is intentionally marked as an explicit human-reviewed WATCH/HOLD judgment because the practical does not provide MOQ, case-pack size or ordering cadence.
