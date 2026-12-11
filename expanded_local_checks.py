from collections import defaultdict
import csv
import io
import json

csv_text = """journal_id,posting_date,account_code,account_name,cost_center,vendor_id,vendor_approved,entry_type,invoice_id,debit_eur,credit_eur,budget_eur,description
JE-1001,2026-11-03,6100,Software Subscriptions,CC-FIN,VND-101,true,AUTO,INV-8801,4200.00,0.00,4000.00,Monthly ERP and analytics licenses
JE-1002,2026-11-05,6200,Advisory & Consulting,CC-OPS,VND-102,true,MANUAL,INV-8841,6500.00,0.00,5000.00,Process mapping workshop phase 1
JE-1003,2026-11-07,2000,Accounts Payable,CC-FIN,VND-101,true,AUTO,INV-8801,0.00,4200.00,0.00,Offset AP entry for INV-8801
JE-1004,2026-11-10,6300,Travel & Expenses,CC-SLS,VND-103,true,AUTO,INV-8812,1850.00,0.00,2200.00,Client site visits Dublin and Cork
JE-1005,2026-11-12,6400,Office Supplies,,VND-104,true,MANUAL,INV-8819,920.00,0.00,1000.00,Stationery and desk equipment
JE-1006,2026-11-15,2000,Accounts Payable,CC-OPS,VND-102,true,MANUAL,INV-8841,0.00,6500.00,0.00,Offset AP entry for INV-8841
JE-1007,2026-11-18,6200,Advisory & Consulting,CC-OPS,VND-102,true,MANUAL,INV-8841,6500.00,0.00,5000.00,Duplicate posting of advisory invoice
JE-1008,2026-11-21,6200,Advisory & Consulting,CC-FIN,VND-999,false,MANUAL,INV-8890,14500.00,0.00,5000.00,Urgent unapproved external consultant fee
JE-1009,2026-11-24,2000,Accounts Payable,CC-FIN,VND-999,false,MANUAL,INV-8890,0.00,14500.00,0.00,Offset AP entry for INV-8890
JE-1010,2026-11-26,6500,Cloud Infrastructure,CC-IT,VND-105,true,AUTO,INV-8901,18400.00,0.00,11000.00,Production cloud compute spike
JE-1011,2026-11-28,2000,Accounts Payable,CC-IT,VND-105,true,AUTO,INV-8901,0.00,18400.00,0.00,Offset AP entry for INV-8901
JE-1012,2026-11-30,6300,Travel & Expenses,CC-SLS,VND-103,true,MANUAL,INV-8915,1150.00,0.00,2200.00,Late November travel accrual"""

rows = list(csv.DictReader(io.StringIO(csv_text.strip())))
total_debits = sum(float(r["debit_eur"]) for r in rows)
total_credits = sum(float(r["credit_eur"]) for r in rows)
net_diff = round(total_debits - total_credits, 2)

debit_invoices = defaultdict(list)
missing_metadata = []
high_risk = []
over_budget = []

for r in rows:
  debit = float(r["debit_eur"])
  budget = float(r["budget_eur"])
  inv_id = r["invoice_id"].strip()
  cc = r["cost_center"].strip()
  vendor = r["vendor_id"].strip()
  approved = r["vendor_approved"].strip().lower() == "true"
  entry_type = r["entry_type"].strip().upper()

  if debit > 0 and inv_id:
    debit_invoices[inv_id].append(r["journal_id"])

  if not cc or not vendor:
    missing_metadata.append(r["journal_id"])

  if not approved or entry_type == "MANUAL":
    high_risk.append(r["journal_id"])

  if budget > 0 and debit > budget:
    over_budget.append({
        "journal_id": r["journal_id"],
        "variance_eur": round(debit - budget, 2),
    })

dup_invoices = {k: v for k, v in debit_invoices.items() if len(v) > 1}

control_summary = {
    "trial_balance": {
        "total_debits": round(total_debits, 2),
        "total_credits": round(total_credits, 2),
        "net_diff": net_diff,
        "balanced": abs(net_diff) < 0.01,
    },
    "duplicate_debit_invoices": dup_invoices,
    "missing_metadata": missing_metadata,
    "high_risk_entries": high_risk,
    "over_budget": over_budget,
}

print(control_summary)
with open("close_triage_report.json", "w", encoding="utf-8") as f:
  json.dump(control_summary, f, indent=2)

print("Saved close_triage_report.json")
