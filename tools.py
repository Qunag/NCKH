"""Tools for Invoice-Contract Audit Agent"""
from typing import Dict, List, Optional, Any
from llama_index.core.tools import FunctionTool
from llama_parse import LlamaParse
from pydantic import BaseModel, Field
import json
import os
from config import LLAMA_CLOUD_API_KEY


# ========== Data Models ==========

class InvoiceData(BaseModel):
    """Structured invoice data"""
    invoice_id: str = Field(description="Invoice ID")
    vendor_name: str = Field(description="Vendor name")
    date: str = Field(description="Invoice date")
    items: List[Dict[str, Any]] = Field(description="List of items with name, quantity, unit_price, total")
    total_amount: float = Field(description="Total invoice amount")
    contract_reference: Optional[str] = Field(description="Referenced contract ID")


class ContractData(BaseModel):
    """Structured contract data"""
    contract_id: str = Field(description="Contract ID")
    vendor_name: str = Field(description="Vendor name")
    valid_from: str = Field(description="Contract start date")
    valid_to: str = Field(description="Contract end date")
    pricing_terms: List[Dict[str, Any]] = Field(description="Pricing terms for items")
    legal_clauses: List[str] = Field(description="Legal clauses and conditions")


class AuditResult(BaseModel):
    """Audit result"""
    status: str = Field(description="PASS, FAIL, or WARNING")
    issues: List[str] = Field(description="List of issues found")
    details: Dict[str, Any] = Field(description="Additional details")


# ========== Tools Implementation ==========

def parse_document_tool(file_path: str, doc_type: str = "invoice") -> str:
    """
    Parse a document (invoice or contract) using LlamaParse.
    
    Args:
        file_path: Path to the document file (PDF, DOCX, etc.)
        doc_type: Type of document - 'invoice' or 'contract'
    
    Returns:
        Parsed text content of the document
    """
    try:
        if not os.path.exists(file_path):
            return f"Error: File not found - {file_path}"
        
        # Initialize LlamaParse
        parser = LlamaParse(
            api_key=LLAMA_CLOUD_API_KEY or "",
            verbose=True
        )
        
        # Parse document
        documents = parser.load_data(file_path)
        
        # Combine all pages
        parsed_text = "\n\n".join([doc.text for doc in documents])
        
        return f"Successfully parsed {doc_type}:\n\n{parsed_text}"
    
    except Exception as e:
        return f"Error parsing document: {str(e)}"


def extract_structured_data_tool(parsed_text: str, data_type: str = "invoice") -> str:
    """
    Extract structured data from parsed text using Ollama LLM.
    
    Args:
        parsed_text: Parsed document text
        data_type: Type of data - 'invoice' or 'contract'
    
    Returns:
        JSON string with structured data
    """
    try:
        from llama_index.llms.ollama import Ollama
        
        # Initialize Ollama
        llm = Ollama(model="llama3.1", request_timeout=60.0)
        
        if data_type == "invoice":
            prompt = f"""Extract invoice information from the following text and return ONLY a valid JSON object with these exact fields:
- invoice_id: the invoice number
- vendor_name: the company/person issuing the invoice
- date: the invoice date in YYYY-MM-DD format
- items: array of items, each with name, quantity, unit_price, total
- total_amount: the total invoice amount
- contract_reference: any contract reference mentioned (or empty string if none)

Text:
{parsed_text}

Return ONLY the JSON object, no explanations:"""
        
        else:  # contract
            prompt = f"""Extract contract information from the following text and return ONLY a valid JSON object with these exact fields:
- contract_id: the contract number
- vendor_name: the vendor/supplier name
- valid_from: start date in YYYY-MM-DD format
- valid_to: end date in YYYY-MM-DD format
- pricing_terms: array of pricing terms with item, agreed_unit_price, min_quantity
- legal_clauses: array of legal clauses/terms

Text:
{parsed_text}

Return ONLY the JSON object, no explanations:"""
        
        # Get response from LLM
        response = llm.complete(prompt)
        response_text = str(response).strip()
        
        # Extract JSON from response (in case LLM adds extra text)
        import re
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            # Validate JSON
            json.loads(json_str)
            return json_str
        
        # Fallback if extraction fails
        print("⚠️  Warning: Could not extract JSON from LLM response, using parsed text analysis")
        
        # Simple fallback extraction
        if data_type == "invoice":
            return json.dumps({
                "invoice_id": "UNKNOWN",
                "vendor_name": "Unknown Vendor",
                "date": "2024-01-01",
                "items": [{"name": "Item", "quantity": 1, "unit_price": 0.0, "total": 0.0}],
                "total_amount": 0.0,
                "contract_reference": ""
            })
        else:
            return json.dumps({
                "contract_id": "UNKNOWN",
                "vendor_name": "Unknown Vendor",
                "valid_from": "2024-01-01",
                "valid_to": "2024-12-31",
                "pricing_terms": [],
                "legal_clauses": []
            })
    
    except Exception as e:
        print(f"⚠️  Error in extraction: {e}")
        # Return minimal valid JSON
        if data_type == "invoice":
            return json.dumps({
                "invoice_id": "ERROR",
                "vendor_name": "Error in extraction",
                "date": "2024-01-01",
                "items": [],
                "total_amount": 0.0,
                "contract_reference": ""
            })
        else:
            return json.dumps({
                "contract_id": "ERROR",
                "vendor_name": "Error",
                "valid_from": "2024-01-01",
                "valid_to": "2024-12-31",
                "pricing_terms": [],
                "legal_clauses": []
            })


def resolve_contract_tool(contract_reference: str) -> str:
    """
    Resolve and retrieve contract data by reference ID.
    
    Args:
        contract_reference: Contract ID or reference number
    
    Returns:
        JSON string with contract data
    """
    # Try to load from JSON file first
    contracts_file = os.path.join("data", "contracts.json")
    
    if os.path.exists(contracts_file):
        try:
            with open(contracts_file, 'r', encoding='utf-8') as f:
                all_contracts = json.load(f)
                
            if contract_reference in all_contracts:
                return json.dumps(all_contracts[contract_reference], indent=2)
        except Exception as e:
            print(f"Warning: Could not load contracts from file: {e}")
    
    # Fallback to hardcoded sample data
    contract_data = {
        "contract_id": contract_reference,
        "vendor_name": "ABC Company",
        "valid_from": "2024-01-01",
        "valid_to": "2024-12-31",
        "pricing_terms": [
            {"item": "Item 1", "agreed_unit_price": 100.0, "min_quantity": 1},
            {"item": "Item 2", "agreed_unit_price": 50.0, "min_quantity": 5}
        ],
        "legal_clauses": [
            "Payment terms: Net 30 days",
            "Delivery within 5 business days",
            "Penalty for late delivery: 1% per day",
            "Force majeure clause applies"
        ],
        "status": "active"
    }
    
    return json.dumps(contract_data, indent=2)


def price_audit_tool(invoice_data: str, contract_data: str) -> str:
    """
    Audit invoice prices against contract terms.
    
    Args:
        invoice_data: JSON string with invoice data
        contract_data: JSON string with contract data
    
    Returns:
        JSON string with audit results
    """
    try:
        invoice = json.loads(invoice_data)
        contract = json.loads(contract_data)
        
        issues = []
        price_discrepancies = []
        
        # Create pricing lookup
        contract_prices = {
            term["item"]: term["agreed_unit_price"]
            for term in contract.get("pricing_terms", [])
        }
        
        # Check each invoice item
        for item in invoice.get("items", []):
            item_name = item.get("name")
            invoice_price = item.get("unit_price")
            
            if item_name in contract_prices:
                contract_price = contract_prices[item_name]
                if invoice_price != contract_price:
                    issues.append(
                        f"Price mismatch for '{item_name}': "
                        f"Invoice=${invoice_price}, Contract=${contract_price}"
                    )
                    price_discrepancies.append({
                        "item": item_name,
                        "invoice_price": invoice_price,
                        "contract_price": contract_price,
                        "difference": invoice_price - contract_price
                    })
            else:
                issues.append(f"Item '{item_name}' not found in contract pricing terms")
        
        audit_result = {
            "status": "FAIL" if issues else "PASS",
            "issues": issues,
            "details": {
                "total_discrepancies": len(price_discrepancies),
                "discrepancies": price_discrepancies,
                "invoice_total": invoice.get("total_amount"),
                "checked_items": len(invoice.get("items", []))
            }
        }
        
        return json.dumps(audit_result, indent=2)
    
    except Exception as e:
        return json.dumps({
            "status": "ERROR",
            "issues": [f"Error during price audit: {str(e)}"],
            "details": {}
        })


def legal_audit_tool(invoice_data: str, contract_data: str) -> str:
    """
    Audit legal compliance between invoice and contract.
    
    Args:
        invoice_data: JSON string with invoice data
        contract_data: JSON string with contract data
    
    Returns:
        JSON string with legal audit results
    """
    try:
        invoice = json.loads(invoice_data)
        contract = json.loads(contract_data)
        
        issues = []
        warnings = []
        
        # Check contract validity period
        from datetime import datetime
        invoice_date = datetime.strptime(invoice.get("date"), "%Y-%m-%d")
        contract_start = datetime.strptime(contract.get("valid_from"), "%Y-%m-%d")
        contract_end = datetime.strptime(contract.get("valid_to"), "%Y-%m-%d")
        
        if not (contract_start <= invoice_date <= contract_end):
            issues.append(
                f"Invoice date {invoice.get('date')} is outside contract validity period "
                f"({contract.get('valid_from')} to {contract.get('valid_to')})"
            )
        
        # Check vendor name match
        if invoice.get("vendor_name") != contract.get("vendor_name"):
            issues.append(
                f"Vendor mismatch: Invoice={invoice.get('vendor_name')}, "
                f"Contract={contract.get('vendor_name')}"
            )
        
        # Check contract status
        if contract.get("status") != "active":
            issues.append(f"Contract is not active: status={contract.get('status')}")
        
        # Check legal clauses (simplified)
        legal_clauses = contract.get("legal_clauses", [])
        if "Payment terms" in str(legal_clauses):
            warnings.append("Ensure payment terms are followed")
        
        audit_result = {
            "status": "FAIL" if issues else ("WARNING" if warnings else "PASS"),
            "issues": issues,
            "warnings": warnings,
            "details": {
                "contract_valid": len(issues) == 0,
                "legal_clauses_count": len(legal_clauses),
                "legal_clauses": legal_clauses
            }
        }
        
        return json.dumps(audit_result, indent=2)
    
    except Exception as e:
        return json.dumps({
            "status": "ERROR",
            "issues": [f"Error during legal audit: {str(e)}"],
            "warnings": [],
            "details": {}
        })


def judge_tool(price_audit_result: str, legal_audit_result: str) -> str:
    """
    Make final judgment based on all audit results.
    
    Args:
        price_audit_result: JSON string with price audit results
        legal_audit_result: JSON string with legal audit results
    
    Returns:
        JSON string with final judgment
    """
    try:
        price_audit = json.loads(price_audit_result)
        legal_audit = json.loads(legal_audit_result)
        
        # Collect all issues
        all_issues = []
        all_issues.extend(price_audit.get("issues", []))
        all_issues.extend(legal_audit.get("issues", []))
        
        warnings = legal_audit.get("warnings", [])
        
        # Determine final status
        if price_audit.get("status") == "ERROR" or legal_audit.get("status") == "ERROR":
            final_status = "ERROR"
            recommendation = "Cannot complete audit due to errors"
        elif all_issues:
            final_status = "REJECTED"
            recommendation = "Invoice REJECTED due to discrepancies and issues"
        elif warnings:
            final_status = "APPROVED_WITH_CONDITIONS"
            recommendation = "Invoice APPROVED but pay attention to warnings"
        else:
            final_status = "APPROVED"
            recommendation = "Invoice APPROVED - all checks passed"
        
        judgment = {
            "final_status": final_status,
            "recommendation": recommendation,
            "total_issues": len(all_issues),
            "total_warnings": len(warnings),
            "issues_summary": all_issues,
            "warnings_summary": warnings,
            "price_audit_status": price_audit.get("status"),
            "legal_audit_status": legal_audit.get("status"),
            "timestamp": "2024-01-15T10:30:00Z"
        }
        
        return json.dumps(judgment, indent=2)
    
    except Exception as e:
        return json.dumps({
            "final_status": "ERROR",
            "recommendation": f"Error making judgment: {str(e)}",
            "total_issues": 0,
            "total_warnings": 0,
            "issues_summary": [],
            "warnings_summary": []
        })


# ========== Create LlamaIndex Tools ==========

def create_agent_tools() -> List[FunctionTool]:
    """Create all tools for the audit agent"""
    
    tools = [
        FunctionTool.from_defaults(
            fn=parse_document_tool,
            name="parse_tool",
            description="Parse an invoice or contract document (PDF, DOCX, etc.) and extract text content using LlamaParse"
        ),
        FunctionTool.from_defaults(
            fn=extract_structured_data_tool,
            name="extract_tool",
            description="Extract structured data (JSON format) from parsed document text. Supports invoice and contract data extraction."
        ),
        FunctionTool.from_defaults(
            fn=resolve_contract_tool,
            name="resolve_contract",
            description="Resolve and retrieve contract data by contract reference ID or number"
        ),
        FunctionTool.from_defaults(
            fn=price_audit_tool,
            name="price_audit",
            description="Audit invoice prices against contract pricing terms. Checks for price discrepancies and calculates differences."
        ),
        FunctionTool.from_defaults(
            fn=legal_audit_tool,
            name="legal_audit",
            description="Audit legal compliance between invoice and contract. Checks contract validity, vendor match, and legal clauses."
        ),
        FunctionTool.from_defaults(
            fn=judge_tool,
            name="judge",
            description="Make final judgment based on price and legal audit results. Provides APPROVED, REJECTED, or APPROVED_WITH_CONDITIONS status."
        )
    ]
    
    return tools
