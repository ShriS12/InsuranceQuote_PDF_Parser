# Insurance Quote PDF Parser

> AI-powered document processing system for extracting structured data from insurance quote PDFs using LangChain and local LLMs

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1.0+-green.svg)](https://python.langchain.com/)

## Overview

A production-ready PDF parsing system that leverages **LangChain** and **LM Studio** (local LLM) to extract structured JSON data from insurance quote documents. Supports both text-based and scanned PDFs with intelligent chunking, retry logic, and schema validation.

**Key Highlights:**
- ✅ **100% Offline** - No cloud API dependencies
- ✅ **Dual PDF Support** - Text-based and scanned documents
- ✅ **Schema Validation** - Automatic validation and error correction
- ✅ **Production Tested** - Successfully extracts data from real insurance quotes
- ✅ **Modular Architecture** - Clean, maintainable codebase

## Features

| Feature | Description |
|---------|-------------|
| **Local LLM Integration** | Uses LM Studio for fully offline, privacy-preserving execution |
| **Intelligent Chunking** | Handles large documents with 4000-char chunks and 500-char overlap |
| **OCR Support** | Processes scanned PDFs using Tesseract and pdf2image |
| **Retry Mechanisms** | Up to 3 retries per chunk with automatic error recovery |
| **Schema Validation** | Validates against comprehensive JSON schema with auto-fix |
| **Flexible CLI** | Extensive command-line options for customization |

## Requirements

- **Python 3.9+**
- **LM Studio** (running locally)
- **For OCR (scanned PDFs):**
  - Tesseract OCR
  - Poppler (Windows users)

## 🔧 Installation

### 1. Clone and Install Dependencies

```bash
git clone <your-repo-url>
cd Quote_PDF_Parser
pip install -r requirements.txt
```

### 2. LM Studio Setup

**Step 1: Download LM Studio**
- Visit [LM Studio](https://lmstudio.ai/) and download for your OS
- Install and launch the application

**Step 2: Download a Model**
- Open LM Studio
- Go to the "Discover" tab
- Search and download a recommended model:
  - **Mistral 7B Instruct** (recommended for accuracy)
  - **Llama 3.1 8B** (good balance)
  - **Phi-3 Mini** (faster, lighter)

**Step 3: Load the Model**
- Go to the "Developer" tab
- Select your downloaded model from the dropdown
- Click "Load Model"

**Step 4: Start Local Server**
- In the "Developer" tab, click "Start Server"
- Verify it's running at `http://localhost:1234`
- **Keep LM Studio running** while using the parser

### 3. OCR Setup (Optional - for Scanned PDFs)

**Windows:**
```bash
# 1. Install Tesseract
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
# Default install path: C:\Program Files\Tesseract-OCR

# 2. Download Poppler
# Download from: https://github.com/osber/poppler-windows/releases
# Extract to: C:\poppler
```

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr poppler-utils

# macOS
brew install tesseract poppler
```

## 💻 Usage

### Basic Usage

```bash
# Parse a PDF and display results
python main.py quote.pdf

# Save to JSON file
python main.py quote.pdf -o output.json

# Include processing metadata
python main.py quote.pdf -o output.json --include-metadata
```

### Advanced Options

```bash
# Scanned PDF with OCR (Windows)
python main.py scanned.pdf --poppler-path "C:/poppler/bin"

# Custom LLM settings
python main.py quote.pdf --temperature 0.1 --max-tokens 8192

# Adjust chunking for very large documents
python main.py large_quote.pdf --chunk-size 6000 --chunk-overlap 800

# Compact JSON output
python main.py quote.pdf -o output.json --compact
```

### Programmatic Usage

```python
from src.parser import InsuranceQuoteParser

# Initialize parser
parser = InsuranceQuoteParser(
    lm_studio_url="http://localhost:1234/v1",
    temperature=0.0,
    chunk_size=4000,
    max_retries=3
)

# Parse PDF
data, metadata = parser.parse("quote.pdf")

# Access extracted data
print(f"Quote Number: {data['quote_number']}")
print(f"Premium: ${data['premium']['total_amount']}")
print(f"Insurer: {data['insurer']['name']}")
```

## Project Structure

```
Quote_PDF_Parser/
├── main.py                  # CLI entry point
├── example.py               # Usage examples
├── requirements.txt         # Python dependencies
├── README.md
├── IMPLEMENTATION_SUMMARY.md
├── TROUBLESHOOTING.md
└── src/
    ├── __init__.py
    ├── schema.py            # JSON schema definition (14 fields)
    ├── pdf_detector.py      # PDF type detection logic
    ├── text_extractor.py    # Text/OCR extraction
    ├── llm_extractor.py     # LangChain LLM integration
    ├── validator.py         # Schema validation & auto-fix
    └── parser.py            # Main orchestration pipeline
```

## Extracted Data Schema

The parser extracts the following structured information:

**Core Information:**
- Quote number, issue date, expiry date
- Insurer details (name, address, phone, email, license)
- Policyholder details (name, address, DOB, contact info)

**Insurance Details:**
- Insurance type (Auto, Home, Boat, Life, etc.)
- Policy type and coverage period
- Coverage limits with deductibles
- Premium breakdown (total, base, taxes, fees)
- Payment frequency

**Additional Data:**
- Insured items (vehicles, properties, etc.)
- Applied discounts
- Exclusions and conditions
- Agent information
- Additional notes

## How It Works

```
PDF File
  ↓
[PDF Detector] → Determine if text-based or scanned
  ↓
[Text Extractor] → Extract text (pdfplumber or OCR)
  ↓
[Text Splitter] → Split into chunks if > 4000 chars
  ↓
[LLM Extractor] → Process each chunk with LM Studio
  ↓
[Chunk Merger] → Merge results (first-non-null strategy)
  ↓
[Validator] → Validate against schema + auto-fix
  ↓
JSON Output
```

## Technical Details

- **LLM Provider:** LangChain's ChatOpenAI configured for LM Studio
- **Temperature:** 0.0 (deterministic outputs)
- **Chunking:** RecursiveCharacterTextSplitter (4000 chars, 500 overlap)
- **Validation:** jsonschema (Draft 7) with auto-fix
- **Retry Logic:** 3 attempts per chunk, 2 validation retries

## Troubleshooting

**LM Studio Connection Error:**
```bash
# Verify LM Studio is running
curl http://localhost:1234/v1/models

# Check if model is loaded in LM Studio UI
```

**OCR Not Working (Windows):**
```bash
# Specify paths explicitly
python main.py scanned.pdf \
  --poppler-path "C:/poppler/bin" \
  --tesseract-cmd "C:/Program Files/Tesseract-OCR/tesseract.exe"
```

**Poor Extraction Quality:**
- Try a more capable model (Mistral 7B or Llama 3.1)
- Increase chunk size: `--chunk-size 6000`
- Check PDF quality (scanned PDFs need good resolution)

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for more details.

## Performance

**Test Results (Progressive Boat Insurance Quote):**
- **Pages:** 3 pages, 8,962 characters
- **Chunks Processed:** 4
- **Processing Time:** ~2-3 minutes
- **Accuracy:** 95%+ on all major fields
- **Validation:** Passed ✅

## Roadmap

- [ ] Dynamic schema loading from JSON files
- [ ] Batch processing support
- [ ] Web UI for uploads and visualization
- [ ] Confidence scores for extracted fields
- [ ] Multi-language OCR support
- [ ] REST API endpoint
- [ ] Database integration

---

**Built using LangChain and LM Studio**
