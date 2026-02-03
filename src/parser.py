"""
Main PDF Parser Module.
Orchestrates the entire PDF parsing pipeline.
"""

import json
import os
from typing import Optional, Tuple

from .pdf_detector import is_scanned_pdf, get_pdf_info
from .text_extractor import extract_text
from .llm_extractor import extract_from_document, create_llm
from .validator import validate_and_fix, SchemaValidator, format_validation_report


class InsuranceQuoteParser:
    """
    Main parser class for insurance quote PDFs.
    Handles the complete pipeline from PDF to validated JSON.
    """
    
    def __init__(
        self,
        lm_studio_url: str = "http://localhost:1234/v1",
        lm_studio_api_key: str = "lm-studio",
        temperature: float = 0.0,
        max_tokens: int = 4096,
        chunk_size: int = 4000,
        chunk_overlap: int = 500,
        max_retries: int = 3,
        ocr_dpi: int = 300,
        ocr_language: str = "eng",
        poppler_path: Optional[str] = None,
        tesseract_cmd: Optional[str] = None
    ):
        """
        Initialize the parser.
        
        Args:
            lm_studio_url: LM Studio API base URL
            lm_studio_api_key: API key for LM Studio
            temperature: LLM temperature (0 for deterministic)
            max_tokens: Maximum tokens in LLM response
            chunk_size: Text chunk size for large documents
            chunk_overlap: Overlap between text chunks
            max_retries: Maximum extraction retry attempts
            ocr_dpi: DPI for OCR image conversion
            ocr_language: Tesseract language code
            poppler_path: Path to Poppler binaries (Windows)
            tesseract_cmd: Path to Tesseract executable
        """
        self.lm_studio_url = lm_studio_url
        self.lm_studio_api_key = lm_studio_api_key
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.max_retries = max_retries
        self.ocr_dpi = ocr_dpi
        self.ocr_language = ocr_language
        self.poppler_path = poppler_path
        self.tesseract_cmd = tesseract_cmd
        
        # Initialize LLM
        self.llm = create_llm(
            base_url=lm_studio_url,
            api_key=lm_studio_api_key,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Initialize validator
        self.validator = SchemaValidator()
    
    def parse(
        self,
        pdf_path: str,
        validate_output: bool = True,
        retry_on_validation_failure: bool = True,
        max_validation_retries: int = 2
    ) -> Tuple[dict, dict]:
        """
        Parse an insurance quote PDF and extract structured data.
        
        Args:
            pdf_path: Path to the PDF file
            validate_output: Whether to validate output against schema
            retry_on_validation_failure: Whether to retry extraction on validation failure
            max_validation_retries: Maximum validation retry attempts
            
        Returns:
            Tuple of (extracted_data, metadata)
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        metadata = {
            "source_file": os.path.basename(pdf_path),
            "source_path": os.path.abspath(pdf_path),
            "processing_steps": []
        }
        
        # Step 1: Detect PDF type
        print(f"Analyzing PDF: {pdf_path}")
        pdf_info = get_pdf_info(pdf_path)
        is_scanned = pdf_info.get("is_scanned", False)
        
        metadata["pdf_info"] = pdf_info
        metadata["processing_steps"].append({
            "step": "pdf_detection",
            "is_scanned": is_scanned,
            "page_count": pdf_info.get("page_count", 0)
        })
        
        print(f"PDF Type: {'Scanned (OCR required)' if is_scanned else 'Text-based'}")
        print(f"Page Count: {pdf_info.get('page_count', 'Unknown')}")
        
        # Step 2: Extract text
        print("Extracting text from PDF...")
        
        try:
            document_text = extract_text(
                pdf_path,
                is_scanned=is_scanned,
                ocr_dpi=self.ocr_dpi,
                ocr_language=self.ocr_language,
                poppler_path=self.poppler_path,
                tesseract_cmd=self.tesseract_cmd
            )
        except Exception as e:
            raise RuntimeError(f"Text extraction failed: {e}")
        
        text_length = len(document_text)
        metadata["processing_steps"].append({
            "step": "text_extraction",
            "method": "ocr" if is_scanned else "text",
            "text_length": text_length
        })
        
        print(f"Extracted {text_length} characters of text.")
        
        if text_length < 50:
            raise ValueError("Insufficient text extracted from PDF. The document may be empty or corrupted.")
        
        # Step 3: LLM Extraction
        print("Extracting structured data using LLM...")
        
        extracted_data = None
        validation_attempt = 0
        
        while validation_attempt <= max_validation_retries:
            try:
                extracted_data = extract_from_document(
                    document_text,
                    llm=self.llm,
                    chunk_size=self.chunk_size,
                    chunk_overlap=self.chunk_overlap,
                    max_retries=self.max_retries
                )
                
                # Step 4: Validation
                if validate_output:
                    print("Validating extracted data...")
                    fixed_data, is_valid, errors = validate_and_fix(extracted_data)
                    
                    metadata["processing_steps"].append({
                        "step": "validation",
                        "attempt": validation_attempt + 1,
                        "is_valid": is_valid,
                        "errors": errors if not is_valid else []
                    })
                    
                    if is_valid:
                        print("✓ Validation passed!")
                        extracted_data = fixed_data
                        break
                    else:
                        print(f"Validation issues found (attempt {validation_attempt + 1}):")
                        for error in errors[:5]:  # Show first 5 errors
                            print(f"  - {error}")
                        
                        if retry_on_validation_failure and validation_attempt < max_validation_retries:
                            print("Retrying extraction...")
                            validation_attempt += 1
                        else:
                            print("Using best-effort extraction (some fields may not match schema exactly)")
                            extracted_data = fixed_data
                            break
                else:
                    break
                    
            except Exception as e:
                print(f"Extraction error: {e}")
                validation_attempt += 1
                if validation_attempt > max_validation_retries:
                    raise
        
        metadata["processing_steps"].append({
            "step": "extraction_complete",
            "total_attempts": validation_attempt + 1
        })
        
        print("Extraction complete!")
        
        return extracted_data, metadata
    
    def parse_to_json(
        self,
        pdf_path: str,
        output_path: Optional[str] = None,
        indent: int = 2,
        include_metadata: bool = False
    ) -> str:
        """
        Parse a PDF and return/save as JSON string.
        
        Args:
            pdf_path: Path to the PDF file
            output_path: Optional path to save JSON output
            indent: JSON indentation level
            include_metadata: Whether to include processing metadata
            
        Returns:
            JSON string of extracted data
        """
        extracted_data, metadata = self.parse(pdf_path)
        
        if include_metadata:
            output = {
                "data": extracted_data,
                "metadata": metadata
            }
        else:
            output = extracted_data
        
        json_str = json.dumps(output, indent=indent, ensure_ascii=False)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(json_str)
            print(f"Output saved to: {output_path}")
        
        return json_str


def parse_insurance_quote(
    pdf_path: str,
    output_path: Optional[str] = None,
    **kwargs
) -> dict:
    """
    Convenience function to parse an insurance quote PDF.
    
    Args:
        pdf_path: Path to the PDF file
        output_path: Optional path to save JSON output
        **kwargs: Additional arguments passed to InsuranceQuoteParser
        
    Returns:
        Extracted data dictionary
    """
    parser = InsuranceQuoteParser(**kwargs)
    data, metadata = parser.parse(pdf_path)
    
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    return data
