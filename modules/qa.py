import os
from groq import Groq

def answer_transcript_question(transcript: str, question: str) -> str:
    """Answer a question using only the provided transcript."""
    client = Groq()
    response = client.chat.completions.create(
        model=os.getenv("GROQ_CHAT_MODEL", "openai/gpt-oss-20b"),
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer questions using only the meeting transcript provided. "
                    "If the transcript does not contain the answer, say so clearly. "
                    "Do not infer or fabricate names, decisions, dates, or action items."
                ),
            },
            {
                "role": "user",
                "content": f"MEETING TRANSCRIPT:\n{transcript}\n\nQUESTION:\n{question}",
            },
        ],
    )
    return response.choices[0].message.content or ""
