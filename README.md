# Auditable Month-End Finance Close & Variance Triage Agent

A control-first finance AI prototype combining **deterministic Python ledger checks** with **Gemini (`gemini-4-hydrogen`) triage commentary** to support month-end close review and exception management.

## Why Control-First Design?
In financial close workflows, LLMs should not perform raw accounting arithmetic or replace deterministic rule checks. This prototype separates responsibilities into two auditable stages:

1. **Deterministic Python Control Engine (`expanded_local_checks.py`):** Runs exact rule-based checks on synthetic general ledger data and writes verified findings to `close_triage_report.json`.
2. **LLM Triage & Reviewer Commentary (`triage_agent.py`):** Reads the verified JSON audit artifact and drafts structured exception summaries and reviewer guidance using the Google GenAI SDK (`v1beta`).

## Controls Tested (Sample 12-Row Ledger)
* **Trial Balance Check:** Compares total debits (`54,020.00`) vs. total credits (`43,600.00`) and flags non-zero net differences (`10,420.00`).
* **Duplicate Invoice Check:** Flags repeat `invoice_id` entries across debit lines (e.g., `INV-8841` on `JE-1002` and `JE-1007`).
* **Missing Metadata Check:** Flags entries missing required fields such as `cost_center` or `vendor_id` (e.g., `JE-1005`).
* **High-Risk & Budget Variance Check:** Flags unapproved vendors, manual postings, and actual debits exceeding budget thresholds.

## Repository Files
* `expanded_local_checks.py` — Runs local control checks on synthetic CSV ledger rows and outputs `close_triage_report.json`.
* `close_triage_report.json` — Structured JSON audit output containing deterministic check results.
* `triage_agent.py` — Loads `close_triage_report.json` and calls Gemini via `google-genai` to generate reviewer triage output.

## How to Run Locally
1. Install the Google GenAI SDK:
   ```bash
   python3 -m pip install google-genai
