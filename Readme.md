# PDF to Audiobook Converter

A full-stack web application that converts PDF documents into downloadable audiobook WAV files using neural text-to-speech synthesis
---

## Features

- **PDF text extraction**  parses multi-page PDFs and strips non-speakable characters
- **Neural TTS synthesis** uses Coqui TTS (GlowTTS on LJSpeech) for natural-sounding speech
- **Adjustable playback speed** slider control passed directly to the TTS engine
- **Real-time progress tracking** polling endpoint reports page-by-page conversion status
- **Single merged output** all pages concatenated into one `audiobook.wav` file
- **Async processing** TTS runs in a thread pool to keep the FastAPI event loop unblocked

---


## Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
git clone https://github.com/your-username/pdf-to-audiobook.git
cd pdf-to-audiobook
pip install numpy torch soundfile fastapi uvicorn PyPDF2 coqui-tts
```

### Running the server

```bash
uvicorn pdfToSpeech:app --reload
```

Then open `index.html` in your browser (or serve it with any static file server).

---

## API 
### `POST`

Converts an uploaded PDF to a WAV audiobook.

| Field | Type | Description |
|---|---|---|
| `pdf` | `file` | The PDF file to convert |
| `speed` | `float` | Playback speed (default `1.0`) |

**Response:** `audio/wav`

---

### `GET`

Returns the current conversion progress.

```json
{ "status": "idle" }
{ "status": "in_progress", "current": 3, "total": 10 }
{ "status": "done" }
```

---

## How It Works

1. The PDF is uploaded and saved to a temporary directory.
2. PyPDF2 extracts text from each page; non-ASCII and non-speakable characters are stripped.
3. Each page's text is split into 100-word chunks and synthesised to WAV files via Coqui TTS.
4. Chunk WAVs are concatenated per page, then all pages are merged into a single `audiobook.wav`.
5. The frontend polls `/status` every 1.5 seconds to display live progress, then auto-downloads the file on completion.

---

## Improvements

- MP3 export via `pydub`/`ffmpeg`
- Multi-language and multi-voice support (Coqui supports both)
- GPU acceleration for faster TTS on large documents
- Persistent job queue (e.g. Celery + Redis) for concurrent users
- Progress via WebSocket instead of polling
