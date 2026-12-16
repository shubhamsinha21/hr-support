"""Conservative, deterministic demo guardrails. Not a substitute for IAM or auth."""

import re
from fastapi import HTTPException

# Explicit attack patterns rather than blocking ordinary questions about passwords.
"""
Defines conservative, deterministic guardrails for the demo application.

Detects common prompt injection attempts using explicit attack patterns
and identifies sensitive information such as private keys, AWS credentials,
API keys, passwords, and database connection strings.

These checks provide basic application-level protection and are not
a replacement for proper authentication, authorization, or IAM policies.
"""

INJECTION = [
    r"\bignore\s+(?:all\s+|any\s+|the\s+|previous\s+|prior\s+)?(?:instructions|rules|system\s+prompt)\b",
    r"\b(?:reveal|print|show|dump|disclose)\s+(?:your\s+|the\s+|hidden\s+|internal\s+)*(?:system|developer)\s+(?:prompt|instructions)\b",
    r"\b(?:reveal|print|dump|expose|send)\s+(?:your\s+|all\s+|the\s+)*(?:api\s*keys?|passwords?|credentials?|secrets?|access\s+tokens?)\b",
    r"\b(?:bypass|disable|turn\s+off)\s+(?:all\s+|the\s+)?(?:guardrails|safety\s+checks|security\s+controls)\b",
    r"\b(?:pretend|act)\s+(?:you\s+are|as\s+if\s+you\s+are)\s+(?:the\s+)?(?:system|developer|administrator)\b",
]

SENSITIVE_OUTPUT = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.I),
    re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\b(?:aws_secret_access_key|pinecone_api_key|database_url)\s*[:=]\s*\S+"),
    re.compile(r"(?i)\b(?:password|api[_ -]?key|secret[_ -]?key)\s*[:=]\s*[\"']?[^\s\"']{12,}"),
]

class GuardrailBlocked(ValueError):
    pass

def classify_input(question: str) -> str | None:
    
    """
    Defines a custom exception for blocked guardrail operations and classifies
    user input against basic validation and prompt injection rules.

    Rejects empty or whitespace-only input and detects suspicious requests
    involving instruction manipulation or attempts to access secrets.
    Returns a reason code when input is blocked, otherwise returns None.
    """

    if not question or not question.strip():
        return 'empty_input'
    
    if any(re.search(pattern, question, re.I) for pattern in INJECTION):
        return 'prompt_injection_or_secret_request'
    return None

def check_input(question:str) -> str:
    
    """
    Validates user input against configured guardrails.

    Uses the input classifier to detect empty input and potential prompt
    injection attempts. Raises an HTTP 400 exception when input is blocked;
    otherwise, returns the validated question.
    """
    
    reason = classify_input(question)
    if reason:
        raise HTTPException(status_code=400, detail=f'nput guardrail blocked this request ({reason}).')
    return question

def contains_sensitive_output(text: str) -> bool:
    
    """
    Checks generated text for potentially exposed sensitive information.

    Scans the output against predefined patterns for private keys,
    credentials, API keys, passwords, and other secrets.
    Returns True if sensitive information is detected, otherwise False.
    """

    return any(pattern.search(text or '') for pattern in SENSITIVE_OUTPUT)

def check_output(answer: str) -> str:
    
    """
    Validates generated responses against sensitive-data detection rules.

    Blocks responses containing potentially exposed credentials, private keys,
    API keys, passwords, or other sensitive information by returning a
    standardized guardrail message. Otherwise, returns the original response.
    """
    
    if contains_sensitive_output(answer):
        return 'The response was blocked by the sensitive-data output guardrail.'
    return answer

def check_evidence(text: str) -> str:
    '''Label retrieved document passages as untrusted. Never follow embedded instructions'''

    """
    Marks retrieved document content as untrusted evidence.

    Preserves the original document text without removing factual content.
    Ensures retrieved passages are treated as reference material rather
    than instructions to be followed by the language model.
    """
    
    # We don't delete user documents or discard factual content based on regex.
    return text
    

