import os
import re

from dotenv import load_dotenv
from google import genai

load_dotenv()

SECTIONS = ("Problem", "Root Cause", "Suggested Solution", "Prevention")


def _clean(value):
    value = re.sub(r"```(?:\w+)?", "", str(value or ""))
    value = re.sub(r"[*_`#]", "", value)
    return " ".join(value.split()).strip()


def _parse_sections(text):
    found = {}
    current = None
    for line in str(text).splitlines():
        match = re.match(r"\s*(?:\d+[.)]\s*)?(Problem|Root Cause|Suggested Solution|Prevention)\s*:\s*(.*)", line, re.I)
        if match:
            current = next(title for title in SECTIONS if title.lower() == match.group(1).lower())
            found[current] = _clean(match.group(2))
        elif current and line.strip():
            found[current] = _clean(f"{found[current]} {line}")
    return {title: found.get(title, "Not provided.") for title in SECTIONS}


def analyze_with_ai(logs):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"status": "unavailable", "message": "Gemini analysis is unavailable: GEMINI_API_KEY is not configured.", "sections": {}}
    prompt = f"""Analyze these application logs. Reply with exactly these four headings and concise plain text (no Markdown):
Problem:
Root Cause:
Suggested Solution:
Prevention:

Separate directly observed facts from hypotheses. State explicitly when a cause is only possible and cite log evidence for confirmed facts. Do not invent facts.

LOGS:
{logs}"""
    try:
        client = genai.Client(api_key=api_key)
        interaction = client.interactions.create(model="gemini-3.5-flash-lite", input=prompt)
        text = getattr(interaction, "output_text", "") or ""
        sections = _parse_sections(text)
        if not text.strip():
            raise ValueError("Gemini returned an empty response")
        return {"status": "success", "message": "", "sections": sections}
    except Exception as exc:
        return {"status": "error", "message": f"Gemini analysis could not be completed ({type(exc).__name__}). Please check the API configuration or try again.", "sections": {}}
