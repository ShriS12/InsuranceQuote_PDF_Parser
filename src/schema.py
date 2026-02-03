"""
Hardcoded JSON Schema for Insurance Quote Documents.
This module defines the schema that extracted data must conform to.
"""

# Insurance Quote JSON Schema - Hardcoded for v1
INSURANCE_QUOTE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "InsuranceQuote",
    "description": "Schema for insurance quote document extraction",
    "type": "object",
    "properties": {
        "quote_number": {
            "type": ["string", "null"],
            "description": "Unique identifier for the insurance quote"
        },
        "quote_date": {
            "type": ["string", "null"],
            "description": "Date the quote was issued (format: YYYY-MM-DD if possible)"
        },
        "expiry_date": {
            "type": ["string", "null"],
            "description": "Date the quote expires (format: YYYY-MM-DD if possible)"
        },
        "insurer": {
            "type": "object",
            "properties": {
                "name": {
                    "type": ["string", "null"],
                    "description": "Name of the insurance company"
                },
                "address": {
                    "type": ["string", "null"],
                    "description": "Address of the insurance company"
                },
                "phone": {
                    "type": ["string", "null"],
                    "description": "Phone number of the insurance company"
                },
                "email": {
                    "type": ["string", "null"],
                    "description": "Email address of the insurance company"
                },
                "license_number": {
                    "type": ["string", "null"],
                    "description": "License or registration number of the insurer"
                }
            },
            "required": ["name"]
        },
        "policyholder": {
            "type": "object",
            "properties": {
                "name": {
                    "type": ["string", "null"],
                    "description": "Full name of the policyholder"
                },
                "address": {
                    "type": ["string", "null"],
                    "description": "Address of the policyholder"
                },
                "phone": {
                    "type": ["string", "null"],
                    "description": "Phone number of the policyholder"
                },
                "email": {
                    "type": ["string", "null"],
                    "description": "Email address of the policyholder"
                },
                "date_of_birth": {
                    "type": ["string", "null"],
                    "description": "Date of birth of the policyholder"
                },
                "identification_number": {
                    "type": ["string", "null"],
                    "description": "ID number (SSN, driver's license, etc.)"
                }
            },
            "required": ["name"]
        },
        "insurance_type": {
            "type": ["string", "null"],
            "description": "Type of insurance (e.g., Auto, Home, Life, Health, Commercial)"
        },
        "coverage": {
            "type": "object",
            "properties": {
                "policy_type": {
                    "type": ["string", "null"],
                    "description": "Specific policy type or plan name"
                },
                "coverage_period": {
                    "type": "object",
                    "properties": {
                        "start_date": {
                            "type": ["string", "null"],
                            "description": "Coverage start date"
                        },
                        "end_date": {
                            "type": ["string", "null"],
                            "description": "Coverage end date"
                        }
                    }
                },
                "coverage_limits": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {
                                "type": ["string", "null"],
                                "description": "Type of coverage (e.g., Liability, Collision, Comprehensive)"
                            },
                            "limit": {
                                "type": ["string", "null"],
                                "description": "Coverage limit amount"
                            },
                            "deductible": {
                                "type": ["string", "null"],
                                "description": "Deductible amount for this coverage"
                            }
                        }
                    },
                    "description": "List of coverage types and their limits"
                }
            }
        },
        "premium": {
            "type": "object",
            "properties": {
                "total_amount": {
                    "type": ["string", "null"],
                    "description": "Total premium amount"
                },
                "currency": {
                    "type": ["string", "null"],
                    "description": "Currency of the premium (e.g., USD, EUR)"
                },
                "payment_frequency": {
                    "type": ["string", "null"],
                    "description": "Payment frequency (e.g., Monthly, Quarterly, Annually)"
                },
                "breakdown": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "item": {
                                "type": ["string", "null"],
                                "description": "Premium line item description"
                            },
                            "amount": {
                                "type": ["string", "null"],
                                "description": "Amount for this line item"
                            }
                        }
                    },
                    "description": "Breakdown of premium components"
                }
            }
        },
        "insured_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": ["string", "null"],
                        "description": "Type of insured item (e.g., Vehicle, Property, Person)"
                    },
                    "description": {
                        "type": ["string", "null"],
                        "description": "Description of the insured item"
                    },
                    "value": {
                        "type": ["string", "null"],
                        "description": "Declared or insured value"
                    },
                    "details": {
                        "type": ["object", "null"],
                        "additionalProperties": True,
                        "description": "Additional details specific to the item type"
                    }
                }
            },
            "description": "List of items/persons being insured"
        },
        "discounts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": ["string", "null"],
                        "description": "Name of the discount"
                    },
                    "amount": {
                        "type": ["string", "null"],
                        "description": "Discount amount or percentage"
                    }
                }
            },
            "description": "Applied discounts"
        },
        "exclusions": {
            "type": "array",
            "items": {
                "type": ["string", "null"]
            },
            "description": "List of exclusions mentioned in the quote"
        },
        "conditions": {
            "type": "array",
            "items": {
                "type": ["string", "null"]
            },
            "description": "Special conditions or terms"
        },
        "agent": {
            "type": "object",
            "properties": {
                "name": {
                    "type": ["string", "null"],
                    "description": "Name of the insurance agent"
                },
                "license_number": {
                    "type": ["string", "null"],
                    "description": "Agent's license number"
                },
                "phone": {
                    "type": ["string", "null"],
                    "description": "Agent's phone number"
                },
                "email": {
                    "type": ["string", "null"],
                    "description": "Agent's email address"
                }
            }
        },
        "additional_notes": {
            "type": ["string", "null"],
            "description": "Any additional notes or remarks from the quote"
        }
    },
    "required": ["insurer", "policyholder"]
}


def get_schema_fields_description() -> str:
    """
    Generate a human-readable description of schema fields for the LLM prompt.
    Returns a formatted string listing all fields the LLM should extract.
    """
    fields = []
    
    def extract_fields(props: dict, prefix: str = "") -> None:
        for key, value in props.items():
            field_path = f"{prefix}{key}" if prefix else key
            desc = value.get("description", "No description")
            field_type = value.get("type", "unknown")
            
            if isinstance(field_type, list):
                field_type = [t for t in field_type if t != "null"][0] if len(field_type) > 1 else field_type[0]
            
            if field_type == "object" and "properties" in value:
                fields.append(f"- {field_path} (object): {desc}")
                extract_fields(value["properties"], f"{field_path}.")
            elif field_type == "array" and "items" in value:
                item_type = value["items"].get("type", "unknown")
                fields.append(f"- {field_path} (array of {item_type}): {desc}")
                if item_type == "object" and "properties" in value["items"]:
                    extract_fields(value["items"]["properties"], f"{field_path}[].")
            else:
                fields.append(f"- {field_path} ({field_type}): {desc}")
    
    extract_fields(INSURANCE_QUOTE_SCHEMA["properties"])
    return "\n".join(fields)


def get_empty_schema_template() -> dict:
    """
    Generate an empty template matching the schema structure.
    All values are set to null.
    """
    def create_empty(props: dict) -> dict:
        result = {}
        for key, value in props.items():
            field_type = value.get("type", "unknown")
            
            if isinstance(field_type, list):
                field_type = [t for t in field_type if t != "null"][0] if len(field_type) > 1 else field_type[0]
            
            if field_type == "object" and "properties" in value:
                result[key] = create_empty(value["properties"])
            elif field_type == "array":
                result[key] = []
            else:
                result[key] = None
        return result
    
    return create_empty(INSURANCE_QUOTE_SCHEMA["properties"])
