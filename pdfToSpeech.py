import os, tempfile, PyPDF2, wave, contextlib, asyncio, re
from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from TTS.api import TTS

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

tts = TTS(model_name="tts_models/en/ljspeech/glow-tts", progress_bar=False, gpu=False)
progress = {}

@app.post("/convert")
async def convert(pdf: UploadFile, speed: float = Form(1.0)):
    try:
        work_dir = tempfile.mkdtemp(prefix="pdf2tts_")
        temp_pdf = os.path.join(work_dir, pdf.filename)
        with open(temp_pdf, "wb") as f:
            f.write(await pdf.read())
        with open(temp_pdf, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            total_pages = len(reader.pages)
            output_files = []
            progress["current"] = 0
            progress["total"] = total_pages
            progress.pop("done", None)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if not text or not text.strip():
                    continue
                text = re.sub(r'[^a-zA-Z0-9.,!?\'"()\- ]+', ' ', text)
                text = re.sub(r'\s+', ' ', text).strip()

                words = text.split()
                sentences = [' '.join(words[i:i+100]) for i in range(0, len(words), 100)]

                page_audio = []
                for j, s in enumerate(sentences):
                    if not s.strip():
                        continue
                    part_path = os.path.join(work_dir, f"page_{i}_part_{j}.wav")
                    await asyncio.to_thread(tts.tts_to_file, text=s.strip(), file_path=part_path, speed=speed)
                    page_audio.append(part_path)
                output_path = os.path.join(work_dir, f"page_{i}.wav")
                with contextlib.closing(wave.open(output_path, "wb")) as out_wav:
                    with contextlib.closing(wave.open(page_audio[0], "rb")) as first:
                        out_wav.setparams(first.getparams())
                    for p in page_audio:
                        with contextlib.closing(wave.open(p, "rb")) as w:
                            out_wav.writeframes(w.readframes(w.getnframes()))
                        os.remove(p)
                output_files.append(output_path)
                progress["current"] = i + 1
        if not output_files:
            return JSONResponse({"error": "No text found in PDF"}, status_code=400)
        merged_path = os.path.join(work_dir, "audiobook.wav")
        with contextlib.closing(wave.open(merged_path, "wb")) as out_wav:
            with contextlib.closing(wave.open(output_files[0], "rb")) as first:
                out_wav.setparams(first.getparams())
            for file in output_files:
                with contextlib.closing(wave.open(file, "rb")) as w:
                    out_wav.writeframes(w.readframes(w.getnframes()))
        progress["done"] = True
        return FileResponse(merged_path, media_type="audio/wav", filename="audiobook.wav")
    except Exception as e:
        progress.clear()
        return JSONResponse({"error": str(e)}, status_code=500)

@app.get("/status")
def status():
    if "done" in progress:
        return JSONResponse({"status": "done"})
    if "current" in progress:
        return JSONResponse({"status": "in_progress", "current": progress["current"], "total": progress["total"]})
    return JSONResponse({"status": "idle"})
