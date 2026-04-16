from app.services.pipeline import collect_case_materials, generate_case_from_materials


def generate_case_draft(source_text: str, attachments_json: str | None = None) -> tuple[str, str]:
    materials = collect_case_materials(source_text, attachments_json)
    if not materials.strip():
        return "", "Нет материалов для генерации кейса."

    draft = generate_case_from_materials(materials)
    return materials, draft