"""Small intent checks that route student messages to the right source."""

import re


WEB_SEARCH_PATTERNS = (
    r"\bsearch\s+(?:the\s+)?(?:internet|web|online)\b",
    r"\b(?:internet|web)\s+search\b",
    r"\blook\s+up\s+(?:this|that|it|.+?)\s+online\b",
    r"\bfind\s+(?:this|that|it|.+?)\s+online\b",
)

QUESTION_ACTIONS = (
    "generate", "create", "make", "write", "prepare", "produce",
    "give me", "provide", "come up with",
)

PDF_REFERENCE_PATTERNS = (
    r"\b(?:the|this|my|selected|uploaded|attached|provided)\s+(?:pdf|document)\b",
    r"\b(?:pdf|document)\s+(?:content|text|material|passages?)\b",
    r"\baccording to\s+(?:the\s+)?(?:uploaded\s+|provided\s+|attached\s+)?(?:pdf|document)\b",
    r"\bbased on\s+(?:the\s+)?(?:uploaded\s+|provided\s+|attached\s+)?(?:pdf|document)\b",
    r"\bfrom\s+(?:the\s+)?(?:uploaded\s+|provided\s+|attached\s+|selected\s+)?(?:pdf|document)\b",
    r"\bin\s+(?:the\s+)?(?:uploaded\s+|provided\s+|attached\s+|selected\s+)?(?:pdf|document)\b",
)


def _matches_any(message, patterns):
    message = message.lower()
    return any(re.search(pattern, message) for pattern in patterns)


def needs_web_search(message):
    """Return whether the student explicitly asks to search online."""
    return _matches_any(message, WEB_SEARCH_PATTERNS)


def asks_for_questions(message):
    """Return whether the student asks to generate questions or a quiz."""
    message = message.lower()
    asks_for_question_set = bool(re.search(r"\bquestions?\b|\bquiz\b", message))
    asks_for_action = any(
        re.search(rf"\b{re.escape(action)}\b", message)
        for action in QUESTION_ACTIONS
    )
    references_pdf = _matches_any(message, PDF_REFERENCE_PATTERNS)
    return asks_for_question_set and (asks_for_action or references_pdf)


def asks_for_explanation(message):
    """Return whether the student asks to learn or understand a topic."""
    return _matches_any(message, (
        r"\bexplain\b",
        r"\bteach\s+me\b",
        r"\bhelp\s+me\s+understand\b",
        r"\bwalk\s+me\s+through\b",
        r"\bsimple\s+explanation\b",
    ))


def asks_for_pdf_reference(message):
    """Return whether the student explicitly asks to use the uploaded document."""
    return _matches_any(message, PDF_REFERENCE_PATTERNS)
