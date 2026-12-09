from pathlib import Path
import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from groq import AuthenticationError, RateLimitError, APIError

from modules.database import initialize_database, save_meeting, get_meetings, get_meeting
from modules.summarizer import summarize_transcript
from modules.transcriber import transcribe_audio
from modules.qa import answer_transcript_question

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")
api_key = os.getenv("GROQ_API_KEY", "").strip()
api_key_configured = bool(api_key and api_key != "your_groq_api_key_here")
DB_PATH = ROOT_DIR / "database" / "meetings.db"
UPLOADS_DIR = ROOT_DIR / "audio" / "recordings"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="MeetMind", page_icon="🎙️", layout="wide")
initialize_database(DB_PATH)

st.title("🎙️ MeetMind")
st.caption("AI-powered meeting transcription, summaries, action items, and transcript Q&A")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", ["New Meeting", "Meeting History"])
    st.divider()
    if not api_key_configured:
        st.warning("Groq API key is not configured. Add GROQ_API_KEY to your .env file.")

def show_api_error(error: Exception) -> None:
    if isinstance(error, AuthenticationError):
        st.error("Groq rejected the API key. Check GROQ_API_KEY in your .env file.")
    elif isinstance(error, RateLimitError):
        st.error("Groq rate limit reached. Wait a little and try again.")
    elif isinstance(error, APIError):
        st.error(f"Groq API error: {error}")
    else:
        st.error(f"Something went wrong: {error}")

if page == "New Meeting":
    with st.sidebar:
        st.header("Meeting details")
        title = st.text_input("Meeting title", value="Untitled meeting")
        audio_file = st.file_uploader(
            "Upload an audio recording",
            type=["mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm"],
        )
        transcribe_clicked = st.button(
            "Transcribe audio", type="primary",
            disabled=audio_file is None or not api_key_configured,
        )

    if "transcript" not in st.session_state:
        st.session_state.transcript = ""
    if "summary" not in st.session_state:
        st.session_state.summary = ""
    if "saved_meeting_id" not in st.session_state:
        st.session_state.saved_meeting_id = None

    if transcribe_clicked and audio_file is not None:
        safe_suffix = Path(audio_file.name).suffix.lower() or ".audio"
        audio_path = UPLOADS_DIR / f"{uuid.uuid4().hex}{safe_suffix}"
        try:
            audio_path.write_bytes(audio_file.getvalue())
            with st.spinner("Transcribing audio with Whisper..."):
                st.session_state.transcript = transcribe_audio(audio_path)
            st.session_state.summary = ""
            st.session_state.saved_meeting_id = None
            st.success("Transcription completed.")
        except Exception as error:
            show_api_error(error)
        finally:
            # Uploaded audio is processed transiently and then removed from the local folder.
            audio_path.unlink(missing_ok=True)

    st.subheader("Transcript")
    transcript = st.text_area(
        "Review or edit the transcript",
        value=st.session_state.transcript,
        height=320,
        placeholder="Upload and transcribe an audio file, or paste a transcript here.",
    )
    st.session_state.transcript = transcript

    left, right = st.columns([1, 1])
    with left:
        generate_clicked = st.button(
            "Generate summary & action items",
            disabled=not transcript.strip() or not api_key_configured,
        )
    with right:
        st.download_button(
            "Download transcript",
            data=transcript,
            file_name="meetmind_transcript.txt",
            mime="text/plain",
            disabled=not transcript.strip(),
        )

    if generate_clicked:
        try:
            with st.spinner("Generating summary, decisions, and action items..."):
                summary = summarize_transcript(transcript)
            meeting_id = save_meeting(
                DB_PATH,
                title=title.strip() or "Untitled meeting",
                transcript=transcript,
                summary=summary,
            )
            st.session_state.summary = summary
            st.session_state.saved_meeting_id = meeting_id
            st.success("Summary generated and meeting saved to history.")
        except Exception as error:
            show_api_error(error)

    if st.session_state.summary:
        st.subheader("Meeting Summary")
        st.markdown(st.session_state.summary)
        st.download_button(
            "Download summary",
            data=st.session_state.summary,
            file_name="meetmind_summary.txt",
            mime="text/plain",
        )

    if st.session_state.transcript.strip() and api_key_configured:
        with st.expander("Ask a question about this transcript"):
            question = st.text_input("Your question", key="transcript_question")
            if st.button("Ask MeetMind", disabled=not question.strip()):
                try:
                    with st.spinner("Finding an answer in the transcript..."):
                        answer = answer_transcript_question(st.session_state.transcript, question)
                    st.markdown(answer)
                except Exception as error:
                    show_api_error(error)

else:
    st.subheader("📚 Meeting History")
    meetings = get_meetings(DB_PATH)
    if not meetings:
        st.info("No saved meetings yet. Create a new meeting and generate its summary.")
    else:
        options = {
            f"{item['title']} — {item['date']} (#{item['id']})": item["id"]
            for item in meetings
        }
        selected_label = st.selectbox("Select a saved meeting", list(options.keys()))
        record = get_meeting(DB_PATH, options[selected_label])
        if record:
            st.markdown(f"### {record['title']}")
            st.caption(f"Saved: {record['date']} · Meeting ID: {record['id']}")
            tabs = st.tabs(["Summary", "Transcript"])
            with tabs[0]:
                st.markdown(record["summary"] or "No summary saved.")
                st.download_button(
                    "Download summary",
                    data=record["summary"],
                    file_name=f"meeting_{record['id']}_summary.txt",
                    mime="text/plain",
                )
            with tabs[1]:
                st.text_area("Saved transcript", record["transcript"], height=350)
                st.download_button(
                    "Download transcript",
                    data=record["transcript"],
                    file_name=f"meeting_{record['id']}_transcript.txt",
                    mime="text/plain",
                )
