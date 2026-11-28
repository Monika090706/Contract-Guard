"""Tools package."""
from src.tools.pdf_parser import extract_text_from_pdf
from src.tools.docx_parser import extract_text_from_docx
from src.tools.risk_calculator import RiskCalculator
from src.tools.report_generator import generate_text_report, generate_pdf_report

__all__ = [
    "extract_text_from_pdf",
    "extract_text_from_docx",
    "RiskCalculator",
    "generate_text_report",
    "generate_pdf_report",
]
