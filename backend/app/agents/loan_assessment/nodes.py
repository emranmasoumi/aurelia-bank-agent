from collections import defaultdict
from typing import Any

from app.agents.loan_assessment.state import LoanAssessmentState
from app.rag.retrieval.service import SemanticRetriever


def intake_node(state: LoanAssessmentState) -> dict[str, Any]:
    """Validate application and transaction data before analysis."""

    application = state.get("application", {})
    financial = state.get("financial_data", {})
    transactions = state.get("transactions", [])
    account = state.get("account", {})
    errors: list[str] = []

    for field in ("id", "applicant", "loan_type", "requested_amount"):
        if application.get(field) in (None, ""):
            errors.append(f"Missing application field: {field}")

    for field in (
        "monthly_income",
        "monthly_expenses",
        "existing_monthly_debt",
        "annual_interest_rate",
        "loan_term_months",
    ):
        if financial.get(field) is None:
            errors.append(f"Missing financial field: {field}")

    if not account:
        errors.append("No bank account is linked to this application.")

    if not transactions:
        errors.append("No bank transactions are available for analysis.")

    if not errors:
        if float(application["requested_amount"]) <= 0:
            errors.append("Requested loan amount must be positive.")
        if float(financial["monthly_income"]) <= 0:
            errors.append("Declared monthly income must be positive.")
        if float(financial["monthly_expenses"]) < 0:
            errors.append("Declared monthly expenses cannot be negative.")
        if float(financial["existing_monthly_debt"]) < 0:
            errors.append("Existing monthly debt cannot be negative.")
        if float(financial["annual_interest_rate"]) < 0:
            errors.append("Annual interest rate cannot be negative.")
        if int(financial["loan_term_months"]) <= 0:
            errors.append("Loan term must be positive.")

    valid_types = {"CREDIT", "DEBIT"}
    for transaction in transactions:
        if transaction.get("type") not in valid_types:
            errors.append(
                "A transaction has an unsupported transaction type."
            )
            break
        if float(transaction.get("amount", 0)) < 0:
            errors.append("A transaction contains a negative amount.")
            break

    return {"errors": errors}


def financial_analysis_node(
    state: LoanAssessmentState,
) -> dict[str, Any]:
    """
    Calculate affordability and analyse six months of transactions.

    Transaction amounts are stored as positive values. CREDIT and DEBIT
    determine the direction of cash flow.
    """

    if state.get("errors"):
        return {}

    application = state["application"]
    financial = state["financial_data"]
    transactions = state["transactions"]
    account = state["account"]
    profile = state.get("customer_profile", {})

    principal = float(application["requested_amount"])
    annual_rate = float(financial["annual_interest_rate"])
    months = int(financial["loan_term_months"])
    monthly_rate = annual_rate / 100 / 12

    if monthly_rate == 0:
        payment = principal / months
    else:
        factor = (1 + monthly_rate) ** months
        payment = principal * monthly_rate * factor / (factor - 1)

    declared_income = float(financial["monthly_income"])
    declared_expenses = float(financial["monthly_expenses"])
    existing_debt = float(financial["existing_monthly_debt"])
    dti = ((existing_debt + payment) / declared_income) * 100

    monthly = defaultdict(
        lambda: {
            "credits": 0.0,
            "debits": 0.0,
            "living_expenses": 0.0,
            "debt_repayments": 0.0,
        }
    )

    total_credits = 0.0
    total_debits = 0.0
    salary_credits = 0.0
    other_credits = 0.0
    living_debits = 0.0
    debt_repayments = 0.0

    for transaction in transactions:
        month_key = transaction["date"][:7]
        amount = float(transaction["amount"])
        category = transaction.get("category", "Other")

        if transaction["type"] == "CREDIT":
            total_credits += amount
            monthly[month_key]["credits"] += amount

            if category.lower() == "salary":
                salary_credits += amount
            else:
                other_credits += amount

        else:
            total_debits += amount
            monthly[month_key]["debits"] += amount

            if category.lower() == "debt repayment":
                debt_repayments += amount
                monthly[month_key]["debt_repayments"] += amount
            else:
                living_debits += amount
                monthly[month_key]["living_expenses"] += amount

    month_count = max(len(monthly), 1)
    average_income = total_credits / month_count
    average_debits = total_debits / month_count
    average_living_expenses = living_debits / month_count
    average_debt_repayments = debt_repayments / month_count
    average_net_cashflow = (total_credits - total_debits) / month_count
    average_salary = salary_credits / month_count
    average_other_income = other_credits / month_count

    income_variance = (
        abs(average_income - declared_income) / declared_income * 100
    )
    expense_variance = (
        abs(average_living_expenses - declared_expenses)
        / max(declared_expenses, 1)
        * 100
    )

    monthly_balances = [
        {
            "month": month,
            "credits": round(values["credits"], 2),
            "debits": round(values["debits"], 2),
            "net_cashflow": round(
                values["credits"] - values["debits"], 2
            ),
        }
        for month, values in sorted(monthly.items())
    ]

    metrics = {
        "currency": application.get("currency", "EUR"),
        "requested_amount": round(principal, 2),
        "loan_term_months": months,
        "annual_interest_rate": round(annual_rate, 2),
        "estimated_monthly_payment": round(payment, 2),
        "declared_monthly_income": round(declared_income, 2),
        "declared_monthly_expenses": round(declared_expenses, 2),
        "existing_monthly_debt_declared": round(existing_debt, 2),
        "dti_ratio": round(dti, 2),
        "transaction_count": len(transactions),
        "months_analysed": month_count,
        "average_monthly_credits": round(average_income, 2),
        "average_monthly_salary": round(average_salary, 2),
        "average_monthly_other_income": round(average_other_income, 2),
        "average_monthly_debits": round(average_debits, 2),
        "average_monthly_living_expenses": round(
            average_living_expenses, 2
        ),
        "average_monthly_debt_repayments": round(
            average_debt_repayments, 2
        ),
        "average_monthly_net_cashflow": round(
            average_net_cashflow, 2
        ),
        "income_variance_percent": round(income_variance, 2),
        "expense_variance_percent": round(expense_variance, 2),
        "current_account_balance": round(
            float(account["current_balance"]), 2
        ),
        "employment_status": profile.get("employment_status", "Unknown"),
        "monthly_cashflow": monthly_balances,
    }

    findings: list[str] = []

    # Illustrative demo thresholds. They are not regulatory requirements.
    if dti > 40:
        risk_level = "Red"
        findings.append(
            "The indicative debt-to-income ratio exceeds the demo "
            "policy's higher-risk reference band."
        )
    elif dti >= 30:
        risk_level = "Amber"
        findings.append(
            "The indicative debt-to-income ratio is within the demo "
            "policy's moderate reference band."
        )
    else:
        risk_level = "Green"
        findings.append(
            "The indicative debt-to-income ratio is below the demo "
            "policy's moderate reference band."
        )

    if average_net_cashflow < 0:
        risk_level = "Red"
        findings.append(
            "Average observed monthly cash flow is negative over "
            "the analysed transaction period."
        )
    elif average_net_cashflow < payment:
        if risk_level == "Green":
            risk_level = "Amber"
        findings.append(
            "Average observed monthly net cash flow is lower than "
            "the estimated instalment for the requested loan."
        )

    if income_variance > 20:
        if risk_level == "Green":
            risk_level = "Amber"
        findings.append(
            "Observed average incoming funds differ materially from "
            "the declared monthly income."
        )

    if expense_variance > 25:
        if risk_level == "Green":
            risk_level = "Amber"
        findings.append(
            "Observed living expenses differ materially from the "
            "declared monthly expenses."
        )

    if month_count < 6:
        if risk_level == "Green":
            risk_level = "Amber"
        findings.append(
            "Fewer than six distinct transaction months were available."
        )

    if profile.get("employment_status") in ("Temporary", "Self-employed"):
        if risk_level == "Green":
            risk_level = "Amber"
        findings.append(
            "Employment status may require additional human assessment "
            "of income continuity."
        )

    findings.append(
        "Transaction analysis uses synthetic demonstration data and "
        "does not independently verify the source or authenticity "
        "of transactions."
    )
    findings.append(
        "The risk category is an indicative review signal, not an "
        "automated lending decision."
    )

    return {
        "monthly_payment": round(payment, 2),
        "dti_ratio": round(dti, 2),
        "financial_metrics": metrics,
        "risk_level": risk_level,
        "findings": findings,
    }


def policy_retrieval_node(
    state: LoanAssessmentState,
) -> dict[str, Any]:
    """Retrieve general policy excerpts without sending customer data."""

    if state.get("errors"):
        return {
            "policy_context": [],
            "policy_sources": [],
            "policy_retrieval_status": "skipped_invalid_input",
            "policy_retrieval_error": "",
        }

    query = (
        "Personal loan credit policy: affordability assessment, "
        "debt-to-income ratio, repayment capacity, income stability, "
        "transaction analysis, financial risk indicators, "
        "and mandatory human review."
    )

    retriever = None

    try:
        retriever = SemanticRetriever()
        results = retriever.search(query, top_k=5)

        if not results:
            return {
                "policy_context": [],
                "policy_sources": [],
                "policy_retrieval_status": "no_results",
                "policy_retrieval_error": "",
            }

        policy_context = []
        policy_sources = []

        for result in results:
            source = result["source"]

            policy_context.append(
                f"[Source: {source['title']} | "
                f"Document ID: {source['document_id']} | "
                f"Version: {source['version']} | "
                f"Status: {source['status']} | "
                f"Page: {source['page']} | "
                f"Section: {source['section']}]\n"
                f"{result['content']}"
            )

            policy_sources.append({
                "document_id": source["document_id"],
                "title": source["title"],
                "version": source["version"],
                "status": source["status"],
                "source_type": source["source_type"],
                "page": source["page"],
                "section": source["section"],
                "chunk_id": result["chunk_id"],
                "similarity": round(float(result["similarity"]), 4),
            })

        return {
            "policy_context": policy_context,
            "policy_sources": policy_sources,
            "policy_retrieval_status": "success",
            "policy_retrieval_error": "",
        }

    except Exception as exc:
        return {
            "policy_context": [],
            "policy_sources": [],
            "policy_retrieval_status": "unavailable",
            "policy_retrieval_error": type(exc).__name__,
        }

    finally:
        if retriever is not None:
            retriever.close()


def _build_fallback_report(
    state: LoanAssessmentState,
) -> dict[str, Any]:
    """Build the verified, deterministic assessment report."""

    errors = state.get("errors", [])
    application = state.get("application", {})

    if errors:
        assessment = {
            "status": "incomplete",
            "risk_level": "Amber",
            "findings": errors,
            "financial_metrics": {},
            "human_review_required": True,
        }
    else:
        findings = list(state.get("findings", []))
        retrieval_status = state.get(
            "policy_retrieval_status", "not_run"
        )

        if state.get("policy_context"):
            findings.append(
                "Relevant excerpts were retrieved from the synthetic "
                "Aurelia demo credit policy. The policy is under review "
                "and is not an authoritative or legally binding policy."
            )
        else:
            findings.append(
                "Policy context was not retrieved successfully. "
                "Policy applicability requires human review."
            )

        assessment = {
            "status": "requires_human_review",
            "risk_level": state.get("risk_level", "Amber"),
            "findings": findings,
            "financial_metrics": state.get("financial_metrics", {}),
            "human_review_required": True,
        }

    assessment["policy_retrieval_status"] = state.get(
        "policy_retrieval_status", "not_run"
    )

    lines = [
        "AURELIA BANK — PRELIMINARY LOAN ASSESSMENT",
        "=" * 48,
        f"Application: {application.get('id', 'N/A')}",
        f"Applicant: {application.get('applicant', 'N/A')}",
        "",
        f"Risk category: {assessment['risk_level']}",
        f"Assessment status: {assessment['status']}",
        "",
        "FINDINGS",
        "--------",
    ]

    lines.extend(f"- {item}" for item in assessment["findings"])

    metrics = assessment.get("financial_metrics", {})
    if metrics:
        lines.extend([
            "",
            "FINANCIAL ANALYSIS",
            "------------------",
        ])

        display_fields = [
            ("Requested amount", "requested_amount"),
            ("Estimated monthly payment", "estimated_monthly_payment"),
            ("Debt-to-income ratio (%)", "dti_ratio"),
            ("Declared monthly income", "declared_monthly_income"),
            ("Average monthly credits", "average_monthly_credits"),
            ("Average monthly living expenses", "average_monthly_living_expenses"),
            ("Average monthly debt repayments", "average_monthly_debt_repayments"),
            ("Average monthly net cash flow", "average_monthly_net_cashflow"),
            ("Current account balance", "current_account_balance"),
            ("Transactions analysed", "transaction_count"),
            ("Months analysed", "months_analysed"),
        ]

        currency = metrics.get("currency", "EUR")
        for label, key in display_fields:
            value = metrics.get(key)
            if value is not None:
                if key in ("transaction_count", "months_analysed"):
                    lines.append(f"{label}: {value}")
                elif key == "dti_ratio":
                    lines.append(f"{label}: {value:.2f}%")
                else:
                    lines.append(f"{label}: {value:,.2f} {currency}")

        lines.extend([
            "",
            "MONTHLY CASH FLOW",
            "-----------------",
        ])
        for month in metrics.get("monthly_cashflow", []):
            lines.append(
                f"{month['month']}: credits {month['credits']:,.2f}, "
                f"debits {month['debits']:,.2f}, "
                f"net {month['net_cashflow']:,.2f} {currency}"
            )

    sources = state.get("policy_sources", [])
    lines.extend([
        "",
        "CREDIT POLICY REFERENCES",
        "------------------------",
    ])

    if sources:
        for index, source in enumerate(sources, start=1):
            lines.append(
                f"[{index}] {source['title']} | "
                f"Document: {source['document_id']} | "
                f"Version: {source['version']} | "
                f"Status: {source['status']} | "
                f"Page: {source['page']} | "
                f"Section: {source['section']} | "
                f"Chunk: {source['chunk_id']}"
            )
    else:
        lines.append(
            f"Policy retrieval status: "
            f"{state.get('policy_retrieval_status', 'not_run')}"
        )

    lines.extend([
        "",
        "IMPORTANT",
        "---------",
        "This is a synthetic demonstration assessment. The demo policy "
        "and its illustrative thresholds are not regulatory requirements. "
        "The risk category is not an approval or rejection decision. "
        "A qualified human reviewer must assess the evidence and make "
        "the final lending decision.",
    ])

    return {
        "assessment": assessment,
        "report": "\n".join(lines),
    }


def report_node(state: LoanAssessmentState) -> dict[str, Any]:
    """Add an optional LLM executive summary to the Python report."""

    fallback = _build_fallback_report(state)

    if state.get("errors"):
        return {
            **fallback,
            "report_source": "python_fallback",
            "report_error": "",
        }

    try:
        from dotenv import load_dotenv
        from langchain_google_genai import ChatGoogleGenerativeAI

        from app.core.config_loader import get_config_section

        load_dotenv()
        llm_config = get_config_section("llm")

        if llm_config.get("provider") != "google":
            raise ValueError("Unsupported LLM provider.")

        if llm_config.get("allow_paid_models") is not False:
            raise ValueError("Paid models are not permitted by configuration.")

        model = ChatGoogleGenerativeAI(
            model=llm_config["model"],
            max_output_tokens=min(
                llm_config.get("max_output_tokens", 256), 256
            ),
            timeout=llm_config.get("timeout", 60),
            max_retries=llm_config.get("max_retries", 1),
        )

        prompt = f"""
Write a concise professional executive summary for a human loan officer.

Use only the supplied findings. Do not invent facts.
Do not include numbers, dates, IDs, percentages or monetary amounts.
Do not recommend approval or rejection.
Do not claim that transactions or documents have been independently verified.
State that the assessment is preliminary and requires human review.
Maximum 100 words.

Risk category: {fallback["assessment"]["risk_level"]}
Findings: {fallback["assessment"]["findings"]}

Retrieved policy excerpts:
{state.get("policy_context", [])}

The policy is synthetic demo material and may be under review.
It is not authoritative, legally binding or a regulatory standard.
"""

        response = model.invoke(prompt)
        content = response.content

        if isinstance(content, str):
            summary = content.strip()
        elif isinstance(content, list):
            summary = "\n".join(
                block.get("text", "")
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
            ).strip()
        else:
            summary = ""

        if not summary or len(summary) > 1000:
            raise ValueError("Invalid LLM summary length.")

        if any(character.isdigit() for character in summary):
            raise ValueError("LLM summary contains numerical values.")

        forbidden = {
            "approve", "approved", "approval",
            "reject", "rejected", "rejection",
            "eligible", "ineligible",
        }
        words = summary.lower().replace("-", " ").split()
        if any(word in forbidden for word in words):
            raise ValueError("LLM summary contains decision language.")

        report = (
            "LLM-GENERATED EXECUTIVE SUMMARY\n"
            "--------------------------------\n"
            f"{summary}\n\n"
            f"{fallback['report']}"
        )

        return {
            **fallback,
            "report": report,
            "report_source": "gemini",
            "report_error": "",
        }

    except Exception as exc:
        return {
            **fallback,
            "report_source": "python_fallback",
            "report_error": (
                f"{type(exc).__name__}: {str(exc)[:250]}"
            ),
        }
