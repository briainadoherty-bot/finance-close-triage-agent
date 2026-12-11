import json
import os
from google import genai

client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY"),
    http_options={"api_version": "v1beta"},
)

tools = [
    {
        "type": "google_search",
    },
]

generation_config = {
    "max_output_tokens": 65536,
    "thinking_level": "medium",
}

system_instruction = """You are an Auditable Month-End Finance Close & Variance Triage Agent designed for finance leadership and internal audit teams.

Operating rules:
1. Always use Python code execution for all math, totals, variances, and control checks. Never perform arithmetic mentally.
2. Run four mandatory control checks on the ledger data:
   - Trial balance check: sum of debits vs. sum of credits and net difference.
   - Duplicate invoice check: any invoice_id appearing more than once on debit lines (or unusual repetition).
   - Missing metadata check: any row missing cost_center or vendor_id.
   - High-risk exception check: any entry where vendor_approved is false OR entry_type is MANUAL with debit_eur >= 5000.
3. For variance analysis, compare actual debit_eur against budget_eur where budget_eur > 0, calculate variance_eur and variance_pct, and flag variances > 15% or > EUR 3,000.
4. Any item failing a control check or exceeding the variance threshold must be tagged "HOLD_FOR_REVIEW" with a clear reason and required human approver role (e.g., Financial Controller, IT Lead, AP Manager).
5. Clearly separate deterministic Python check results from narrative commentary, and state any assumptions explicitly."""

with open("close_triage_report.json", "r", encoding="utf-8") as f:
  triage_data = json.load(f)

prompt_input = f"""Review these verified month-end close control check results and draft a concise triage summary for a finance reviewer:

{json.dumps(triage_data, indent=2)}
"""

interaction = client.interactions.create(
    model="models/gemini-4-hydrogen",
    input=prompt_input,
    system_instruction=system_instruction,
    tools=tools,
    generation_config=generation_config,
    response_mime_type="application/json",
)

print(interaction.steps[-1])
