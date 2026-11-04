# Lecturify

Turns a classroom recording into short, structured study notes, fully offline. Whisper transcribes the audio on
your CPU and a local Phi-3 model (through Ollama) condenses the transcript into bullet-point Markdown notes. No
audio or text leaves your machine.

[How the repo fits together (gitdiagram)](https://gitdiagram.com/HarshSalunkhe2005/Lecturify)

## What it does

- **Transcribe**: `faster-whisper` (`base` model, int8 on CPU) with language detection (`backend/transcribe.py`).
- **Condense**: Phi-3 is told to stay extremely brief, add nothing the teacher did not say, ignore interruptions,
  and translate mixed-language speech (for example Hinglish) into clear English (`backend/synthesize.py`).
- **Two ways to use it**: a small web page to upload a recording and read the notes, or a one-line command.
- Uploaded audio is deleted after processing.

`backend/Processed_Notes.md` is real output from `backend/sample.wav`; `extreme_test.wav` is a noisier test.

## Run it

Needs Python 3.10+ and [Ollama](https://ollama.com) running locally.

```bash
ollama pull phi3
cd backend
pip install flask markdown faster-whisper ollama
```

Web app:

```bash
python app.py            # http://localhost:5000, upload an audio file
```

Command line:

```bash
python main.py sample.wav    # writes Processed_Notes.md
```

## Project layout

```
backend/app.py          Flask app: / (upload page) and POST /process-audio
backend/main.py         CLI: audio file in, Processed_Notes.md out
backend/transcribe.py   faster-whisper transcription
backend/synthesize.py   Phi-3 note generation via Ollama
backend/templates, static   the upload page
```
