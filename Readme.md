# PDF TO SPEECH
Turns any pdf into mp3 , files are given via user freindly ui 
## REQUIREMENTS
PYTHON < 3.10
``` bash
pip install numpy torch soundfile fastapi uvicorn PyPDF2 coqui-tts
```
## TO RUN
``` bash
uvicorn pdfToSpeech:app --reload
```
and run server on vscode for the frontend

