"""
PDF Type Detector Module.
Determines whether a PDF is text-based or scanned (image-based).
"""

import os
from pypdf import PdfReader


def is_scanned_pdf(pdf_path: str, text_threshold: int = 100) -> bool:
    """
    Detect whether a PDF is scanned (image-based) or text-based.
    
    A PDF is considered scanned if the total extractable text
    is below the threshold across all pages.
    
    Args:
        pdf_path: Path to the PDF file
        text_threshold: Minimum characters to consider it text-based
        
    Returns:
        True if the PDF appears to be scanned, False if text-based
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    try:
        reader = PdfReader(pdf_path)
        total_text = ""
        
        for page in reader.pages:
            text = page.extract_text() or ""
            total_text += text.strip()
            
            # Early exit if we have enough text
            if len(total_text) > text_threshold:
                return False
        
        # If total extracted text is below threshold, it's likely scanned
        return len(total_text.strip()) < text_threshold
        
    except Exception as e:
        print(f"Warning: Error detecting PDF type: {e}")
        # Default to assuming it's scanned if we can't read it
        return True


def get_pdf_info(pdf_path: str) -> dict:
    """
    Get basic information about the PDF.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Dictionary containing PDF metadata
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    try:
        reader = PdfReader(pdf_path)
        metadata = reader.metadata or {}
        
        return {
            "page_count": len(reader.pages),
            "is_encrypted": reader.is_encrypted,
            "title": metadata.get("/Title", None),
            "author": metadata.get("/Author", None),
            "creator": metadata.get("/Creator", None),
            "producer": metadata.get("/Producer", None),
            "is_scanned": is_scanned_pdf(pdf_path)
        }
    except Exception as e:
        return {
            "error": str(e),
            "page_count": 0,
            "is_scanned": True
        }
