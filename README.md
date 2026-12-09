# MeetMind 🎙️

MeetMind is an AI-powered meeting assistant built with **Streamlit**, **Groq Whisper**, and a Groq-hosted chat model. It helps turn meeting recordings or pasted transcripts into organized meeting notes.

> **Portfolio project / educational prototype.** AI-generated transcripts, summaries, and answers may contain errors. Review outputs before relying on them. Do not upload confidential or sensitive meeting recordings without appropriate permission.

## Features

- Upload common audio formats (`mp3`, `mp4`, `mpeg`, `mpga`, `m4a`, `wav`, `webm`)
- Transcribe audio using `whisper-large-v3-turbo`
- Paste or edit transcript text manually
- Generate structured meeting notes with **Summary**, **Decisions**, and **Action Items**
- Save meeting title, transcript, and summary to a local SQLite database
- Browse saved meetings in Meeting History
- Ask questions about the transcript with transcript-grounded Q&A
- Download transcripts and summaries as text files

## Tech Stack

- Python
- Streamlit
- Groq API (Whisper transcription and chat completion)
- SQLite
- python-dotenv

## Project Structure

```text
meetmind-ai-meeting-assistant/
├── app.py
├── modules/
│   ├── __init__.py
│   ├── database.py
│   ├── qa.py
│   ├── summarizer.py
│   └── transcriber.py
├── audio/
│   └── recordings/
│       └── .gitkeep
├── database/
│   └── .gitkeep
├── .env.example
├── .gitignore
├── requirements.txt
├── setup.ps1
└── README.md
```

Local audio uploads are processed from the `audio/recordings/` directory and removed after transcription. Meeting history is stored in a local SQLite file at `database/meetings.db`. Local recordings and the database are excluded from Git.

## Setup

### Prerequisites

- Python 3.10 or newer
- A Groq API key: [Create one at Groq Console](https://console.groq.com/keys)

### macOS / Linux

1. Clone the repository and move into the project directory:

   ```bash
   git clone https://github.com/YOUR_USERNAME/meetmind-ai-meeting-assistant.git
   cd meetmind-ai-meeting-assistant
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies and create your local environment file:

   ```bash
   pip install -r requirements.txt
   cp .env.example .env
   ```

4. Edit `.env` and replace the placeholder with your Groq API key:

   ```env
   GROQ_API_KEY=your_actual_key
   GROQ_CHAT_MODEL=openai/gpt-oss-20b
   ```

5. Launch the app:

   ```bash
   streamlit run app.py
   ```

### Windows PowerShell

Run the included setup script:

```powershell
.\setup.ps1
```

Then add your Groq API key to `.env` and launch:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Usage

1. Open MeetMind in your browser after Streamlit starts.
2. In **New Meeting**, enter a meeting title.
3. Upload an audio file and choose **Transcribe audio**, or paste a transcript into the text area.
4. Review and edit the transcript.
5. Click **Generate summary & action items**. The result is saved to the local meeting history.
6. Download the transcript or summary as needed.
7. Use the transcript Q&A expander to ask a question about the meeting.
8. Open **Meeting History** to revisit saved meetings.

## Configuration

| Environment variable | Purpose | Default |
|---|---|---|
| `GROQ_API_KEY` | API key used for Groq requests | Required |
| `GROQ_CHAT_MODEL` | Chat model used for summary and Q&A | `openai/gpt-oss-20b` |

If the default chat model is not available for your account, set `GROQ_CHAT_MODEL` to a currently available Groq model.

## Privacy and Security

- Never commit `.env` or expose your API key.
- `.gitignore` excludes the local SQLite database and recordings.
- Audio uploads are deleted from the app's local recordings folder after the transcription attempt.
- Transcripts are sent to the configured Groq API to generate summaries and Q&A responses.
- Use only audio recordings you have permission to process; consider removing names or sensitive details before uploading.

## Current Limitations

- This MVP uses uploaded audio files; it does not provide live microphone recording or real-time transcription.
- Q&A is based on the transcript provided to the model and is not a retrieval-augmented generation (RAG) pipeline.
- Meeting data is stored locally in SQLite; there is no user authentication or cloud sync.
- AI output quality depends on audio clarity, transcript quality, model behavior, and API availability.

## Acknowledgements

Built as an academic AI-powered meeting assistant project using Streamlit and Groq API services.
