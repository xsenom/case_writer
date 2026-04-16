import json
from pathlib import Path

from app.config import OPENAI_TEXT_MODEL
from app.prompts import CASE_SYSTEM_PROMPT
from app.services.file_extractors import extract_text_from_file
from app.services.openai_client import client


def collect_case_materials(source_text: str | None, attachments_json: str | None) -> str:
    chunks = []

    if source_text and source_text.strip():
        chunks.append("=== Исходный текст пользователя ===\n" + source_text.strip())

    if attachments_json:
        try:
            attachments = json.loads(attachments_json)
        except Exception:
            attachments = []

        for item in attachments:
            rel_path = item.get("path", "")
            if not rel_path:
                continue

            local_path = rel_path.lstrip("/")
            try:
                extracted = extract_text_from_file(local_path)
            except Exception as e:
                extracted = f"[Ошибка обработки файла: {item.get('original_name', 'file')} :: {e}]"

            if extracted and extracted.strip():
                chunks.append(
                    f"=== Материал из файла: {item.get('original_name', 'file')} ===\n{extracted.strip()}"
                )

    return "\n\n".join(chunks).strip()


def generate_case_from_materials(materials_text: str) -> str:
    response = client.responses.create(
        model=OPENAI_TEXT_MODEL,
        instructions=CASE_SYSTEM_PROMPT,
        input=(
            "Собери кейс для публикации на сайте из следующих материалов.\n\n"
            f"{materials_text}"
        ),
    )
    return response.output_text.strip()