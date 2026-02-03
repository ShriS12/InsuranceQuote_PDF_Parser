"""
LLM-based Structured Data Extraction Module.
Uses LangChain with local LLM (LM Studio) for extracting insurance quote data.
"""

import json
import re
from typing import Optional, List, Any

from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.exceptions import OutputParserException

from .schema import INSURANCE_QUOTE_SCHEMA, get_schema_fields_description, get_empty_schema_template


# LM Studio Configuration
LM_STUDIO_BASE_URL = "http://localhost:1234/v1"
LM_STUDIO_API_KEY = "lm-studio"  # Dummy key for local LLM


def create_llm(
    base_url: str = LM_STUDIO_BASE_URL,
    api_key: str = LM_STUDIO_API_KEY,
    temperature: float = 0.0,
    max_tokens: int = 4096
) -> ChatOpenAI:
    """
    Create a LangChain LLM instance configured for LM Studio.
    
    Args:
        base_url: LM Studio API base URL
        api_key: API key (dummy value for local LLM)
        temperature: Sampling temperature (0 for deterministic)
        max_tokens: Maximum tokens in response
        
    Returns:
        Configured ChatOpenAI instance
    """
    return ChatOpenAI(
        base_url=base_url,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens
    )


def get_extraction_prompt() -> PromptTemplate:
    """
    Create the extraction prompt template optimized for local LLMs.
    
    Returns:
        PromptTemplate for insurance quote extraction
    """
    schema_description = get_schema_fields_description()
    
    template = """You are a precise data extraction assistant. Your task is to extract structured information from an insurance quote document.

CRITICAL INSTRUCTIONS:
1. Extract ONLY the fields listed below from the document text.
2. Return ONLY valid JSON with no additional text, explanations, or markdown.
3. If a field's value is not found in the document, use null.
4. Do NOT infer, guess, or make up values.
5. Do NOT add any fields not listed in the schema.
6. Dates should be in YYYY-MM-DD format when possible.
7. Currency amounts should include the currency symbol or code if present.

FIELDS TO EXTRACT:
{schema_fields}

DOCUMENT TEXT:
{document_text}

OUTPUT (valid JSON only, no markdown code blocks):"""

    return PromptTemplate(
        input_variables=["schema_fields", "document_text"],
        template=template
    )


def get_chunk_extraction_prompt() -> PromptTemplate:
    """
    Create a prompt template for extracting from text chunks.
    
    Returns:
        PromptTemplate for chunk extraction
    """
    schema_description = get_schema_fields_description()
    
    template = """You are a precise data extraction assistant. Extract insurance quote information from this document section.

CRITICAL INSTRUCTIONS:
1. Extract ONLY the fields listed below that appear in this section.
2. Return ONLY valid JSON with no additional text.
3. If a field's value is not in this section, use null.
4. Do NOT guess or infer values.
5. This is a partial document - extract only what you can find here.

FIELDS TO EXTRACT:
{schema_fields}

DOCUMENT SECTION:
{document_text}

OUTPUT (valid JSON only):"""

    return PromptTemplate(
        input_variables=["schema_fields", "document_text"],
        template=template
    )


def create_text_splitter(
    chunk_size: int = 4000,
    chunk_overlap: int = 500
) -> RecursiveCharacterTextSplitter:
    """
    Create a text splitter for handling large documents.
    
    Args:
        chunk_size: Maximum characters per chunk
        chunk_overlap: Overlap between chunks
        
    Returns:
        Configured text splitter
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )


def parse_llm_response(response_text: str) -> dict:
    """
    Parse the LLM response to extract JSON.
    Handles various response formats including markdown code blocks.
    
    Args:
        response_text: Raw LLM response
        
    Returns:
        Parsed dictionary
    """
    text = response_text.strip()
    
    # Try to extract JSON from markdown code blocks
    json_patterns = [
        r'```json\s*([\s\S]*?)\s*```',
        r'```\s*([\s\S]*?)\s*```',
        r'\{[\s\S]*\}'
    ]
    
    for pattern in json_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            try:
                # Clean the match
                json_str = match.strip()
                if not json_str.startswith('{'):
                    # Find the actual JSON object
                    start = json_str.find('{')
                    end = json_str.rfind('}') + 1
                    if start >= 0 and end > start:
                        json_str = json_str[start:end]
                
                return json.loads(json_str)
            except json.JSONDecodeError:
                continue
    
    # Last resort: try to parse the entire text
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise OutputParserException(
            f"Failed to parse LLM response as JSON: {e}\nResponse: {text[:500]}..."
        )


def merge_chunk_results(results: List[dict]) -> dict:
    """
    Merge results from multiple chunks using first-non-null strategy.
    
    Args:
        results: List of extraction results from chunks
        
    Returns:
        Merged result dictionary
    """
    if not results:
        return get_empty_schema_template()
    
    merged = get_empty_schema_template()
    
    def merge_values(target: Any, source: Any) -> Any:
        """Recursively merge values, preferring non-null sources."""
        if source is None:
            return target
        
        if target is None:
            return source
        
        if isinstance(target, dict) and isinstance(source, dict):
            result = target.copy()
            for key, value in source.items():
                if key in result:
                    result[key] = merge_values(result[key], value)
                else:
                    result[key] = value
            return result
        
        if isinstance(target, list) and isinstance(source, list):
            # Merge lists, avoiding duplicates
            seen = set()
            result = []
            for item in target + source:
                item_str = json.dumps(item, sort_keys=True) if isinstance(item, (dict, list)) else str(item)
                if item_str not in seen and item is not None:
                    seen.add(item_str)
                    result.append(item)
            return result
        
        # For scalar values, prefer first non-null (target if both non-null)
        return target if target is not None else source
    
    for result in results:
        merged = merge_values(merged, result)
    
    return merged


def extract_with_retry(
    llm: ChatOpenAI,
    prompt: PromptTemplate,
    document_text: str,
    schema_fields: str,
    max_retries: int = 3
) -> dict:
    """
    Extract data from text with retry logic for malformed outputs.
    
    Args:
        llm: LangChain LLM instance
        prompt: Extraction prompt template
        document_text: Text to extract from
        schema_fields: Schema field descriptions
        max_retries: Maximum retry attempts
        
    Returns:
        Extracted data dictionary
    """
    last_error = None
    
    for attempt in range(max_retries):
        try:
            # Format the prompt
            formatted_prompt = prompt.format(
                schema_fields=schema_fields,
                document_text=document_text
            )
            
            # Call the LLM
            response = llm.invoke(formatted_prompt)
            response_text = response.content if hasattr(response, 'content') else str(response)
            
            # Parse the response
            result = parse_llm_response(response_text)
            return result
            
        except OutputParserException as e:
            last_error = e
            print(f"Attempt {attempt + 1} failed: {e}")
            
            if attempt < max_retries - 1:
                # Add error context to prompt for retry
                document_text = f"[Previous extraction failed. Please ensure valid JSON output.]\n\n{document_text}"
        
        except Exception as e:
            last_error = e
            print(f"Attempt {attempt + 1} error: {e}")
    
    # If all retries failed, return empty template
    print(f"All extraction attempts failed. Last error: {last_error}")
    return get_empty_schema_template()


def extract_from_document(
    document_text: str,
    llm: Optional[ChatOpenAI] = None,
    chunk_size: int = 4000,
    chunk_overlap: int = 500,
    max_retries: int = 3
) -> dict:
    """
    Extract structured data from a document.
    Handles large documents by splitting into chunks.
    
    Args:
        document_text: Full document text
        llm: LangChain LLM instance (created if not provided)
        chunk_size: Size of text chunks for large documents
        chunk_overlap: Overlap between chunks
        max_retries: Maximum retry attempts per chunk
        
    Returns:
        Extracted and merged data dictionary
    """
    if llm is None:
        llm = create_llm()
    
    schema_fields = get_schema_fields_description()
    
    # Check if we need to split the document
    if len(document_text) <= chunk_size:
        # Small document - process directly
        prompt = get_extraction_prompt()
        return extract_with_retry(
            llm, prompt, document_text, schema_fields, max_retries
        )
    
    # Large document - split and merge
    print(f"Document is large ({len(document_text)} chars). Splitting into chunks...")
    
    splitter = create_text_splitter(chunk_size, chunk_overlap)
    chunks = splitter.split_text(document_text)
    
    print(f"Processing {len(chunks)} chunks...")
    
    prompt = get_chunk_extraction_prompt()
    chunk_results = []
    
    for i, chunk in enumerate(chunks):
        print(f"Processing chunk {i + 1}/{len(chunks)}...")
        result = extract_with_retry(llm, prompt, chunk, schema_fields, max_retries)
        chunk_results.append(result)
    
    # Merge all chunk results
    print("Merging chunk results...")
    return merge_chunk_results(chunk_results)
