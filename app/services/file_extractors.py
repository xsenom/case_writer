import subprocess
from pathlib import Path
from typing import Optional

from docx import Document
from pypdf import PdfReader

from app.config import OPENAI_TRANSCRIBE_MODEL
from app.services.openai_client import client


TEXT_EXTENSIONS = {".txt"}
DOCX_EXTENSIONS = {".docx"}
PDF_EXTENSIONS = {".pdf"}

AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".webm"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}


def read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def read_docx(path: Path) -> str:
    doc = Document(str(path))
    parts = []
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:
            parts.append(text)
    return "\n".join(parts)


def read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    parts = []
    for page in reader.pages:
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            parts.append(text)
    return "\n\n".join(parts)


def extract_audio_from_video(video_path: Path) -> Path:
    output_audio = video_path.with_suffix(".mp3")

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "libmp3lame",
        "-ar",
        "16000",
        "-ac",
        "1",
        str(output_audio),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return output_audio


def transcribe_audio(path: Path) -> str:
    with path.open("rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model=OPENAI_TRANSCRIBE_MODEL,
            file=audio_file,
        )
    return transcription.text.strip()


def extract_text_from_file(path_str: str) -> str:
    path = Path(path_str)
    ext = path.suffix.lower()

    if ext in TEXT_EXTENSIONS:
        return read_txt(path)

    if ext in DOCX_EXTENSIONS:
        return read_docx(path)

    if ext in PDF_EXTENSIONS:
        return read_pdf(path)

    if ext in AUDIO_EXTENSIONS:
        return transcribe_audio(path)

    if ext in VIDEO_EXTENSIONS:
        audio_path = extract_audio_from_video(path)
        return transcribe_audio(audio_path)

    return ""