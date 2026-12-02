from langgraph.graph import END, START, StateGraph

from app.agents.loan_assessment.nodes import (
    document_check_node,
    financial_analysis_node,
    intake_node,
    report_node,
)
from app.agents.loan_assessment.state import LoanAssessmentState


def build_loan_assessment_graph():
    workflow = StateGraph(LoanAssessmentState)

    workflow.add_node("intake", intake_node)
    workflow.add_node("document_check", document_check_node)
    workflow.add_node("financial_analysis", financial_analysis_node)
    workflow.add_node("report", report_node)

    workflow.add_edge(START, "intake")
    workflow.add_edge("intake", "document_check")
    workflow.add_edge("document_check", "financial_analysis")
    workflow.add_edge("financial_analysis", "report")
    workflow.add_edge("report", END)

    return workflow.compile()


loan_assessment_graph = build_loan_assessment_graph()
