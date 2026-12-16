from app.observability import trace
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from app.aws import embed, answer
from app.vector import search
from app.config import settings
from app.guardrails import check_input, check_output

class State(TypedDict, total=False):
    question: str
    principal: Any
    passages: list
    answer: str
    sources: str
    status: str
    history: list
    
# Nodes

@trace("guard")
def guard(s): return {'question':check_input(s['question'])}
"""
Validates incoming user questions before they enter the RAG workflow.

Uses the input guardrails to detect empty or potentially malicious
requests. Returns the validated question as an updated graph state.
"""

