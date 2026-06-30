from pathlib import Path

from claude_agent_sdk import query, ClaudeAgentOptions
from claude_agent_sdk.types import ResultMessage

MODEL = "claude-opus-4-8"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def build_prompt(topic: str) -> str:
    """Build the instruction sent to Reuven to run the full content pipeline."""
    return (
        f'נושא המחקר מהמשתמש: "{topic}".\n\n'
        "אתה ראובן, מנכ\"ל הצוות. הפעל את ה-pipeline המלא מקצה לקצה לפי ההנחיות "
        "ב-CLAUDE.md: חן (מחקר ואיסוף מקורות) → יעל (כתיבה ושכתוב) → יובל (תמונות) → "
        "יעל (שילוב סופי) → גיא (QA). כל סוכן כותב את התוצר שלו לקבצים הרגילים שלו "
        "(Content/, Output/, yuval/outputs/, guy/QA_Reports/). אל תציג שאלות הבהרה — "
        "פעל לפי שיקול דעתך עד שיש תוצר סופי מאושר."
    )


async def run_pipeline(topic: str) -> str:
    """Run Reuven's pipeline headlessly via the Claude Agent SDK.

    Returns Reuven's final result text. Raises on SDK/runtime errors.
    """
    options = ClaudeAgentOptions(
        cwd=str(PROJECT_ROOT),
        model=MODEL,
        permission_mode="bypassPermissions",  # local, trusted: let agents write files / run bash
        setting_sources=["project"],  # load .claude/agents, .claude/skills, CLAUDE.md
    )

    final_text = ""
    async for message in query(prompt=build_prompt(topic), options=options):
        if isinstance(message, ResultMessage):
            final_text = message.result or ""
    return final_text
