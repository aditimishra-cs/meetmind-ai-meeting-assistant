import os
from groq import Groq

def summarize_transcript(transcript: str) -> str:
    """Create a concise summary with decisions and action items."""
    client = Groq()
    response = client.chat.completions.create(
        model=os.getenv("GROQ_CHAT_MODEL", "openai/gpt-oss-20b"),
        messages=[
            {
                "role": "system",
                "content": (
                    "You summarize meeting transcripts. Return concise Markdown "
                    "with sections: Summary, Decisions, and Action Items. "
                    "Use only information stated in the transcript. If a section "
                    "has no information, say 'Not specified'. Do not invent facts."
                ),
            },
            {"role": "user", "content": transcript},
        ],
    )
    return response.choices[0].message.content or ""
