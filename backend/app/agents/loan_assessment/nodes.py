
from typing import Any

from app.agents.loan_assessment.state import LoanAssessmentState
from app.rag.retrieval.service import SemanticRetriever


def intake_node(state: LoanAssessmentState) -> dict[str, Any]:
    """Validate the basic loan application and financial inputs."""

    application = state.get("application", {})
    financial = state.get("financial_data", {})
    errors = []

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

    if not errors:
        if float(application["requested_amount"]) <= 0:
            errors.append("Requested loan amount must be positive.")

        if float(financial["monthly_income"]) <= 0:
            errors.append("Monthly income must be positive.")

        if float(financial["loan_term_months"]) <= 0:
            errors.append("Loan term must be positive.")

        if float(financial["annual_interest_rate"]) < 0:
            errors.append("Annual interest rate cannot be negative.")

        if float(financial["monthly_expenses"]) < 0:
            errors.append("Monthly expenses cannot be negative.")

        if float(financial["existing_monthly_debt"]) < 0:
            errors.append("Existing monthly debt cannot be negative.")

    return {"errors": errors}


def document_check_node(state: LoanAssessmentState) -> dict[str, Any]:
    """Identify missing documents; this node does not verify authenticity."""

    required = state.get(
        "required_documents",
        ["identity_document", "income_proof", "bank_statements"],
    )
    received = set(state.get("documents_received", []))

    missing = [doc for doc in required if doc not in received]

    return {"missing_documents": missing}


def policy_retrieval_node(
    state: LoanAssessmentState,
) -> dict[str, Any]:
    """
    Retrieve general demo-policy context without sending applicant data
    to the external embedding provider.
    """

    # Invalid application data should not trigger an external embedding call.
    if state.get("errors"):
        return {
            "policy_context": [],
            "policy_sources": [],
            "policy_retrieval_status": "skipped_invalid_input",
            "policy_retrieval_error": "",
        }

    # Keep this query generic: never include names, account details,
    # income, debts, requested amounts, or other applicant-specific data.
    query = (
        "Personal loan credit policy: affordability assessment, "
        "debt-to-income calculation, required supporting documents, "
        "income and employment assessment, risk indicators, "
        "missing information, and mandatory human review."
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
                "similarity": round(result["similarity"], 4),
            })

        return {
            "policy_context": policy_context,
            "policy_sources": policy_sources,
            "policy_retrieval_status": "success",
            "policy_retrieval_error": "",
        }

    except Exception as exc:
        error_type = type(exc).__name__
        print(
            "Policy retrieval failed. Continuing without retrieved policy "
            f"context. Error type: {error_type}"
        )

        return {
            "policy_context": [],
            "policy_sources": [],
            "policy_retrieval_status": "unavailable",
            "policy_retrieval_error": error_type,
        }

    finally:
        if retriever is not None:
            retriever.close()


def financial_analysis_node(
    state: LoanAssessmentState,
) -> dict[str, Any]:
    """Calculate indicative repayment and debt-to-income metrics."""

    if state.get("errors"):
        return {}

    application = state["application"]
    financial = state["financial_data"]

    principal = float(application["requested_amount"])
    annual_rate = float(financial["annual_interest_rate"])
    months = int(financial["loan_term_months"])

    monthly_rate = annual_rate / 100 / 12

    if monthly_rate == 0:
        payment = principal / months
    else:
        factor = (1 + monthly_rate) ** months
        payment = principal * monthly_rate * factor / (factor - 1)

    income = float(financial["monthly_income"])
    existing_debt = float(financial["existing_monthly_debt"])

    dti = ((existing_debt + payment) / income) * 100

    return {
        "monthly_payment": round(payment, 2),
        "dti_ratio": round(dti, 2),
    }


def _build_fallback_report(
    state: LoanAssessmentState,
) -> dict[str, Any]:
    """Build a deterministic report without using an LLM."""

    errors = state.get("errors", [])
    missing = state.get("missing_documents", [])

    if errors:
        assessment = {
            "status": "incomplete",
            "findings": errors,
            "human_review_required": True,
        }
    else:
        findings = []

        if missing:
            findings.append(
                "Required documents are missing: " + ", ".join(missing)
            )

        retrieval_status = state.get(
            "policy_retrieval_status", "not_run"
        )

        if state.get("policy_context"):
            findings.append(
                "Demo policy context was retrieved. Its source status and "
                "applicability require human review; it is not an approved "
                "or authoritative lending policy."
            )
        elif retrieval_status == "unavailable":
            findings.append(
                "Policy retrieval was unavailable. No policy-based "
                "conclusion should be drawn from this assessment."
            )
        elif retrieval_status == "skipped_invalid_input":
            findings.append(
                "Policy retrieval was skipped because application "
                "validation failed."
            )
        else:
            findings.append(
                "No relevant policy context was retrieved. "
                "Policy applicability requires human review."
            )

        findings.append(
            "Financial ratios are indicative calculations, not a credit decision."
        )

        assessment = {
            "status": "requires_review",
            "findings": findings,
            "monthly_payment": state.get("monthly_payment"),
            "dti_ratio": state.get("dti_ratio"),
            "missing_documents": missing,
            "human_review_required": True,
        }

    assessment["policy_retrieval_status"] = state.get(
        "policy_retrieval_status", "not_run"
    )
    assessment["policy_sources"] = state.get("policy_sources", [])

    application = state.get("application", {})

    report = [
        "AURELIA BANK — PRELIMINARY LOAN ASSESSMENT",
        "=" * 48,
        f"Application: {application.get('id', 'N/A')}",
        f"Applicant: {application.get('applicant', 'N/A')}",
        "",
        f"Assessment status: {assessment['status']}",
        "",
        "Findings:",
        *[f"- {item}" for item in assessment["findings"]],
        "",
        "Human review and final decision are required.",
    ]

    policy_sources = state.get("policy_sources", [])
    policy_context = state.get("policy_context", [])

    if policy_sources:
        report.extend([
            "",
            "RETRIEVED POLICY REFERENCES — DEMO / HUMAN REVIEW REQUIRED",
            "-----------------------------------------------------------",
        ])

        for index, source in enumerate(policy_sources):
            report.append(
                f"[{index + 1}] {source['title']} | "
                f"Document ID: {source['document_id']} | "
                f"Version: {source['version']} | "
                f"Status: {source['status']} | "
                f"Page: {source['page']} | "
                f"Section: {source['section']} | "
                f"Similarity: {source['similarity']:.4f} | "
                f"Chunk: {source['chunk_id']}"
            )

            if index < len(policy_context):
                report.append(policy_context[index])

    else:
        report.extend([
            "",
            "POLICY RETRIEVAL",
            "----------------",
            f"Status: {state.get('policy_retrieval_status', 'not_run')}",
        ])

        if state.get("policy_retrieval_error"):
            report.append(
                f"Error type: {state['policy_retrieval_error']}"
            )

    if assessment.get("monthly_payment") is not None:
        report.extend([
            "",
            f"Estimated monthly payment: "
            f"{assessment['monthly_payment']:.2f}",
            f"Indicative debt-to-income ratio: "
            f"{assessment['dti_ratio']:.2f}%",
        ])

    return {
        "assessment": assessment,
        "report": "\n".join(report),
    }


def report_node(state: LoanAssessmentState) -> dict[str, Any]:
    """Generate an LLM executive summary and preserve verified Python data."""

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
            raise ValueError("Paid models are not permitted.")

        model = ChatGoogleGenerativeAI(
            model=llm_config["model"],
            max_output_tokens=min(
                llm_config.get("max_output_tokens", 256), 256
            ),
            timeout=llm_config.get("timeout", 60),
            max_retries=llm_config.get("max_retries", 1),
        )

        prompt = f"""
You are a professional banking report-writing assistant.

Write a concise executive summary of this preliminary loan assessment
for a human loan officer.

Use only the supplied facts. Do not invent information.
Do not include any numbers, percentages, dates, IDs, or monetary amounts.
Do not approve, reject, recommend approval, or recommend rejection.
Do not claim that documents have been verified.
Explain that this is a preliminary assessment requiring human review.
Use professional English. Maximum 120 words.

Assessment facts:
{fallback["assessment"]["findings"]}

Assessment status:
{fallback["assessment"]["status"]}

Retrieved policy context:
{state.get("policy_context", [])}

Policy retrieval status:
{state.get("policy_retrieval_status", "not_run")}

Treat retrieved policy excerpts as demo reference material only.
Do not describe an under-review document as approved, authoritative,
legally binding, or verified. The excerpts do not override the
deterministic Python calculations or the requirement for human review.
"""

        response = model.invoke(prompt)
        content = response.content

        if isinstance(content, str):
            summary = content.strip()
        elif isinstance(content, list):
            text_parts = [
                block.get("text", "")
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
            ]
            summary = "\n".join(text_parts).strip()
        else:
            summary = ""

        if not summary:
            raise ValueError("The LLM returned an empty summary.")

        if len(summary) > 1200:
            raise ValueError("The LLM summary exceeded the length limit.")

        if any(character.isdigit() for character in summary):
            raise ValueError("The LLM summary contains numerical values.")

        forbidden_terms = (
            "approve",
            "approved",
            "approval",
            "reject",
            "rejected",
            "rejection",
            "eligible",
            "ineligible",
        )

        words = summary.lower().replace("-", " ").split()
        if any(term in words for term in forbidden_terms):
            raise ValueError("The LLM summary contains decision language.")

        final_report = (
            "LLM-GENERATED EXECUTIVE SUMMARY\n"
            "--------------------------------\n"
            f"{summary}\n\n"
            "VERIFIED ASSESSMENT DATA (GENERATED BY PYTHON)\n"
            "----------------------------------------------\n"
            f"{fallback['report']}"
        )

        return {
            "assessment": fallback["assessment"],
            "report": final_report,
            "report_source": "gemini",
            "report_error": "",
        }

    except Exception as exc:
        error_type = type(exc).__name__
        error_message = str(exc)[:300]

        print(
            "LLM report generation failed validation or execution. "
            f"Using Python fallback. "
            f"Error: {error_type}: {error_message}"
        )

        return {
            **fallback,
            "report_source": "python_fallback",
            "report_error": f"{error_type}: {error_message}",
        }
