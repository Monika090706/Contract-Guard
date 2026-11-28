"""Contract Parsing Agent: Extracts raw text from PDF, DOCX, and TXT documents."""
from pathlib import Path
from typing import Any, Dict
from src.agents.base.agent import BaseAgent
from src.tools.pdf_parser import extract_text_from_pdf
from src.tools.docx_parser import extract_text_from_docx


class ContractParsingAgent(BaseAgent):
    """Parses multi-format contracts into standardized raw text."""

    def __init__(self):
        super().__init__(
            name="ContractParsingAgent",
            role="Document Parser & OCR Specialist",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_path_str = context.get("file_path")
        if not file_path_str:
            raise ValueError("file_path is missing from context")

        file_path = Path(file_path_str)
        ext = file_path.suffix.lower()
        extracted_text = ""

        if ext == ".pdf":
            extracted_text = extract_text_from_pdf(str(file_path))
        elif ext == ".docx":
            extracted_text = extract_text_from_docx(str(file_path))
        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                extracted_text = f.read()
        else:
            raise ValueError(f"Unsupported file format for text extraction: {ext}")

        extracted_text = extracted_text.strip()
        lines = [line.strip() for line in extracted_text.splitlines() if line.strip()]

        return {
            "file_type": ext.lstrip("."),
            "character_count": len(extracted_text),
            "line_count": len(lines),
            "raw_text": extracted_text,
            "preview_snippet": extracted_text[:300] + ("..." if len(extracted_text) > 300 else ""),
            "extraction_method": "native_parser_with_ocr_fallback",
        }
