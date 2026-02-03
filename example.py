"""
Example usage of the Insurance Quote PDF Parser
"""

from src.parser import InsuranceQuoteParser
import json

# Initialize the parser
parser = InsuranceQuoteParser(
    lm_studio_url="http://localhost:1234/v1",
    temperature=0.0,
    chunk_size=4000,
    max_retries=3
)

# Parse a PDF
pdf_path = "path/to/your/quote.pdf"

try:
    # Extract data
    data, metadata = parser.parse(pdf_path)
    
    # Print results
    print("=" * 60)
    print("EXTRACTION SUCCESSFUL")
    print("=" * 60)
    print(f"\nQuote Number: {data.get('quote_number', 'N/A')}")
    print(f"Insurer: {data.get('insurer', {}).get('name', 'N/A')}")
    print(f"Policyholder: {data.get('policyholder', {}).get('name', 'N/A')}")
    print(f"Insurance Type: {data.get('insurance_type', 'N/A')}")
    print(f"Premium: {data.get('premium', {}).get('total_amount', 'N/A')}")
    
    # Save to file
    output_file = "extracted_data.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Full data saved to: {output_file}")
    
    # Print metadata
    print(f"\nProcessing Steps: {len(metadata['processing_steps'])}")
    print(f"PDF Type: {'Scanned' if metadata['pdf_info']['is_scanned'] else 'Text-based'}")
    print(f"Pages: {metadata['pdf_info']['page_count']}")
    
except Exception as e:
    print(f"Error: {e}")
