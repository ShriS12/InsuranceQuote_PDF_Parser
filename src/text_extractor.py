"""
PDF Text Extraction Module.
Supports both text-based PDFs and scanned PDFs (via OCR).
"""

import os
from typing import Optional
import pdfplumber
from pypdf import PdfReader

# OCR modules are loaded lazily to avoid import-time issues
OCR_AVAILABLE = None  # Will be determined on first use
_pdf2image = None
_pytesseract = None


def _load_ocr_modules():
    """Lazily load OCR modules to avoid import-time numpy conflicts."""
    global OCR_AVAILABLE, _pdf2image, _pytesseract
    
    if OCR_AVAILABLE is not None:
        return OCR_AVAILABLE
    
    try:
        import pdf2image
        import pytesseract
        _pdf2image = pdf2image
        _pytesseract = pytesseract
        OCR_AVAILABLE = True
    except ImportError:
        OCR_AVAILABLE = False
    
    return OCR_AVAILABLE


def extract_text_from_text_pdf(pdf_path: str, use_pdfplumber: bool = True) -> str:
    """
    Extract text from a text-based PDF.
    
    Args:
        pdf_path: Path to the PDF file
        use_pdfplumber: If True, use pdfplumber; otherwise use pypdf
        
    Returns:
        Extracted text as a single string
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    text_parts = []
    
    if use_pdfplumber:
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    text_parts.append(page_text)
        except Exception as e:
            print(f"pdfplumber failed, falling back to pypdf: {e}")
            return extract_text_from_text_pdf(pdf_path, use_pdfplumber=False)
    else:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    
    return "\n\n".join(text_parts)


def extract_text_from_scanned_pdf(
    pdf_path: str,
    dpi: int = 300,
    language: str = "eng",
    poppler_path: Optional[str] = None,
    tesseract_cmd: Optional[str] = None
) -> str:
    """
    Extract text from a scanned PDF using OCR.
    
    Args:
        pdf_path: Path to the PDF file
        dpi: DPI for image conversion (higher = more accurate but slower)
        language: Tesseract language code
        poppler_path: Path to Poppler binaries (required on Windows)
        tesseract_cmd: Path to Tesseract executable
        
    Returns:
        OCR-extracted text as a single string
    """
    # Load OCR modules lazily
    if not _load_ocr_modules():
        raise ImportError(
            "OCR dependencies not available. "
            "Install pdf2image and pytesseract for scanned PDF support."
        )
    
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    # Configure Tesseract path if provided
    if tesseract_cmd:
        _pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    
    # Convert PDF pages to images
    convert_kwargs = {"dpi": dpi}
    if poppler_path:
        convert_kwargs["poppler_path"] = poppler_path
    
    try:
        images = _pdf2image.convert_from_path(pdf_path, **convert_kwargs)
    except Exception as e:
        raise RuntimeError(
            f"Failed to convert PDF to images. "
            f"Ensure Poppler is installed and accessible. Error: {e}"
        )
    
    text_parts = []
    
    for i, image in enumerate(images):
        try:
            # Perform OCR on each page image
            page_text = _pytesseract.image_to_string(image, lang=language)
            text_parts.append(page_text.strip())
        except Exception as e:
            print(f"Warning: OCR failed on page {i + 1}: {e}")
            text_parts.append("")
    
    return "\n\n".join(text_parts)


def extract_text(
    pdf_path: str,
    is_scanned: bool = False,
    ocr_dpi: int = 300,
    ocr_language: str = "eng",
    poppler_path: Optional[str] = None,
    tesseract_cmd: Optional[str] = None
) -> str:
    """
    Extract text from a PDF file, automatically handling both text and scanned PDFs.
    
    Args:
        pdf_path: Path to the PDF file
        is_scanned: Whether the PDF is scanned (if True, uses OCR)
        ocr_dpi: DPI for OCR image conversion
        ocr_language: Tesseract language code for OCR
        poppler_path: Path to Poppler binaries (Windows)
        tesseract_cmd: Path to Tesseract executable
        
    Returns:
        Extracted text as a single clean string
    """
    if is_scanned:
        text = extract_text_from_scanned_pdf(
            pdf_path,
            dpi=ocr_dpi,
            language=ocr_language,
            poppler_path=poppler_path,
            tesseract_cmd=tesseract_cmd
        )
    else:
        text = extract_text_from_text_pdf(pdf_path)
    
    # Clean up the text
    return clean_text(text)


def clean_text(text: str) -> str:
    """
    Clean extracted text by removing excessive whitespace and normalizing.
    
    Args:
        text: Raw extracted text
        
    Returns:
        Cleaned text
    """
    # Replace multiple spaces with single space
    import re
    text = re.sub(r' +', ' ', text)
    
    # Replace multiple newlines with double newline
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Strip leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    # Remove empty lines at start and end
    return text.strip()
