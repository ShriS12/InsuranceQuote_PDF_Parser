#!/usr/bin/env python3
"""
Insurance Quote PDF Parser - Main Runner Script
Usage: python main.py <pdf_path> [options]
"""

import argparse
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.parser import InsuranceQuoteParser


def main():
    parser = argparse.ArgumentParser(description="Parse insurance quote PDFs.")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument("-o", "--output", dest="output_path", help="Output JSON path")
    parser.add_argument("--include-metadata", action="store_true")
    parser.add_argument("--compact", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--api-key", default="lm-studio")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--chunk-size", type=int, default=4000)
    parser.add_argument("--chunk-overlap", type=int, default=500)
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--ocr-dpi", type=int, default=300)
    parser.add_argument("--ocr-language", default="eng")
    parser.add_argument("--poppler-path", help="Poppler binaries path (Windows OCR)")
    parser.add_argument("--tesseract-cmd", help="Tesseract executable path")
    parser.add_argument("--no-validate", action="store_true")
    parser.add_argument("-q", "--quiet", action="store_true")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.pdf_path):
        print(f"Error: PDF not found: {args.pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        quote_parser = InsuranceQuoteParser(
            lm_studio_url=args.lm_studio_url,
            lm_studio_api_key=args.api_key,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
            max_retries=args.max_retries,
            ocr_dpi=args.ocr_dpi,
            ocr_language=args.ocr_language,
            poppler_path=args.poppler_path,
            tesseract_cmd=args.tesseract_cmd
        )
        
        data, metadata = quote_parser.parse(args.pdf_path, validate_output=not args.no_validate)
        output = {"data": data, "metadata": metadata} if args.include_metadata else data
        json_out = json.dumps(output, indent=None if args.compact else 2, ensure_ascii=False)
        
        if args.output_path:
            with open(args.output_path, 'w', encoding='utf-8') as f:
                f.write(json_out)
            print(f"Saved to: {args.output_path}")
        else:
            print("\n" + "=" * 50 + "\nEXTRACTED DATA:\n" + "=" * 50)
            print(json_out)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
