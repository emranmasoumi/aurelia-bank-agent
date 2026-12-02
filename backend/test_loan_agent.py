from pprint import pprint

from app.agents.loan_assessment.graph import loan_assessment_graph


sample_input = {
    "application": {
        "id": "LN-2026-TEST-001",
        "applicant": "Alex Morgan",
        "loan_type": "Personal Loan",
        "requested_amount": 25000,
    },
    "financial_data": {
        "monthly_income": 4500,
        "monthly_expenses": 1800,
        "existing_monthly_debt": 400,
        "annual_interest_rate": 7.5,
        "loan_term_months": 60,
    },
    "documents_received": [
        "identity_document",
        "income_proof",
    ],
}

result = loan_assessment_graph.invoke(sample_input)

print("\n===== ASSESSMENT =====")
pprint(result.get("assessment"))

print("\n===== REPORT =====")
print(result.get("report"))

print("\n===== REPORT TRACEABILITY =====")
print("Report source:", result.get("report_source"))
print("Report error:", result.get("report_error") or "None")

assert result.get("assessment", {}).get("human_review_required") is True
assert result.get("assessment", {}).get("monthly_payment") == 500.95
assert result.get("assessment", {}).get("dti_ratio") == 20.02
assert "500.95" in result.get("report", "")
assert "20.02%" in result.get("report", "")
assert "bank_statements" in result.get("report", "")
assert result.get("report_source") in ("gemini", "python_fallback")

print("All loan assessment checks: PASSED")

# Verify deterministic fallback for invalid application input.
invalid_result = loan_assessment_graph.invoke({
    "application": {
        "id": "LN-INVALID-001",
        "applicant": "Test Applicant",
    },
    "financial_data": {},
})

assert invalid_result["assessment"]["status"] == "incomplete"
assert invalid_result["assessment"]["human_review_required"] is True
assert invalid_result["report_source"] == "python_fallback"
assert invalid_result["report_error"] == ""
assert invalid_result["errors"]

print("Fallback validation test: PASSED")
