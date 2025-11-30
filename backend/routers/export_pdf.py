from fastapi import APIRouter, Body, Response
from typing import Dict
from fpdf import FPDF
import io

router = APIRouter()

@router.post("/export_pdf")
def export_pdf(request: Dict = Body(...)):
    """
    Expects JSON: { "markdown": "...", "diagram": "..." }
    Returns: PDF file (application/pdf)
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    text = request.get("markdown", "") + "\n\n" + (request.get("diagram", "") or "")
    for line in text.splitlines():
        pdf.multi_cell(0, 8, line)

    pdf_bytes = pdf.output(dest="S").encode("latin1")
    return Response(content=pdf_bytes, media_type="application/pdf", headers={
        "Content-Disposition": "attachment; filename=system_design.pdf"
    })