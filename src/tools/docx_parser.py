"""DOCX document parser extracting text from paragraphs, headings, and tables."""
from pathlib import Path
import docx
from src.config.logging_config import logger


def extract_text_from_docx(file_path: str) -> str:
    """Extract full structured text from a .docx file.

    Args:
        file_path: Path to the target docx file.

    Returns:
        Structured extracted text.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"DOCX file not found at: {file_path}")

    doc = docx.Document(str(path))
    content_blocks = []

    # Extract paragraphs
    for p in doc.paragraphs:
        txt = p.text.strip()
        if txt:
            content_blocks.append(txt)

    # Extract tables
    for table in doc.tables:
        table_rows = []
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                table_rows.append(" | ".join(row_cells))
        if table_rows:
            content_blocks.append("\n".join(table_rows))

    full_text = "\n\n".join(content_blocks)
    logger.info("Extracted %d characters from DOCX: %s", len(full_text), path.name)
    return full_text
