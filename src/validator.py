"""
JSON Schema Validation Module.
Validates extracted data against the hardcoded insurance quote schema.
"""

import json
from typing import Tuple, List, Optional
from jsonschema import validate, ValidationError, Draft7Validator

from .schema import INSURANCE_QUOTE_SCHEMA, get_empty_schema_template


def validate_against_schema(data: dict) -> Tuple[bool, List[str]]:
    """
    Validate extracted data against the insurance quote schema.
    
    Args:
        data: Extracted data dictionary
        
    Returns:
        Tuple of (is_valid, list of error messages)
    """
    errors = []
    
    validator = Draft7Validator(INSURANCE_QUOTE_SCHEMA)
    
    for error in sorted(validator.iter_errors(data), key=lambda e: e.path):
        path = ".".join(str(p) for p in error.path) if error.path else "root"
        errors.append(f"{path}: {error.message}")
    
    return len(errors) == 0, errors


def ensure_schema_compliance(data: dict) -> dict:
    """
    Ensure the data structure matches the schema.
    Adds missing required fields with null values.
    
    Args:
        data: Raw extracted data
        
    Returns:
        Schema-compliant data dictionary
    """
    template = get_empty_schema_template()
    
    def merge_with_template(template: dict, data: dict) -> dict:
        """Recursively merge data with template, keeping template structure."""
        if not isinstance(data, dict):
            return template
        
        result = template.copy()
        
        for key, default_value in template.items():
            if key in data:
                value = data[key]
                
                if isinstance(default_value, dict) and isinstance(value, dict):
                    result[key] = merge_with_template(default_value, value)
                elif isinstance(default_value, list) and isinstance(value, list):
                    # Keep the data list, but ensure each item matches schema if objects
                    result[key] = value
                else:
                    result[key] = value
        
        return result
    
    return merge_with_template(template, data)


def validate_and_fix(data: dict) -> Tuple[dict, bool, List[str]]:
    """
    Validate data and attempt to fix schema compliance issues.
    
    Args:
        data: Extracted data to validate
        
    Returns:
        Tuple of (fixed_data, was_originally_valid, errors_found)
    """
    # First, ensure basic structure compliance
    compliant_data = ensure_schema_compliance(data)
    
    # Validate the compliant data
    is_valid, errors = validate_against_schema(compliant_data)
    
    return compliant_data, is_valid, errors


def format_validation_report(is_valid: bool, errors: List[str]) -> str:
    """
    Format a human-readable validation report.
    
    Args:
        is_valid: Whether validation passed
        errors: List of error messages
        
    Returns:
        Formatted report string
    """
    if is_valid:
        return "✓ Validation passed: Output matches schema."
    
    report = "✗ Validation failed with the following errors:\n"
    for error in errors:
        report += f"  - {error}\n"
    
    return report


class SchemaValidator:
    """
    Schema validation class with retry support.
    """
    
    def __init__(self, schema: dict = None):
        """
        Initialize the validator.
        
        Args:
            schema: JSON schema to use (defaults to INSURANCE_QUOTE_SCHEMA)
        """
        self.schema = schema or INSURANCE_QUOTE_SCHEMA
        self.validator = Draft7Validator(self.schema)
    
    def validate(self, data: dict) -> Tuple[bool, List[str]]:
        """
        Validate data against the schema.
        
        Args:
            data: Data to validate
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        for error in sorted(self.validator.iter_errors(data), key=lambda e: e.path):
            path = ".".join(str(p) for p in error.path) if error.path else "root"
            errors.append(f"{path}: {error.message}")
        
        return len(errors) == 0, errors
    
    def is_valid(self, data: dict) -> bool:
        """
        Quick check if data is valid.
        
        Args:
            data: Data to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            validate(instance=data, schema=self.schema)
            return True
        except ValidationError:
            return False
    
    def get_required_fields(self) -> List[str]:
        """
        Get list of required fields from the schema.
        
        Returns:
            List of required field names
        """
        return self.schema.get("required", [])
