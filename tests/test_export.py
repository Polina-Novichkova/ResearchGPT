from docx import Document

from services.export import export_to_docx, export_to_pdf


def test_export_to_docx():
    report = "# Введение\n\nТекст исследования.\n\n- Первый пункт"

    file = export_to_docx(report)

    document = Document(file)

    text = "\n".join(
        paragraph.text for paragraph in document.paragraphs
    )

    assert "ResearchGPT" in text
    assert "Введение" in text
    assert "Текст исследования." in text
    assert "Первый пункт" in text


def test_export_to_pdf():
    report = "# Введение\n\nТекст исследования."

    file = export_to_pdf(report)

    content = file.read()

    assert content.startswith(b"%PDF")
    assert len(content) > 0