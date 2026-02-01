"""Invoice-Contract Audit Agent using Ollama (Local LLM) - Simple Version"""
from llama_index.llms.ollama import Ollama
from typing import Optional
import json

from tools import (
    resolve_contract_tool,
    price_audit_tool,
    legal_audit_tool,
    judge_tool
)

# Config
AGENT_NAME = "Invoice-Contract Audit Agent (Ollama)"
AGENT_DESCRIPTION = "An intelligent agent that audits invoices against contracts, checking prices, legal compliance, and making final judgments."


class InvoiceContractAuditAgentOllama:
    """
    Simple agent that handles invoice-contract audit workflow using Ollama.
    Uses direct tool orchestration instead of agent framework.
    """
    
    def __init__(
        self,
        model: str = "llama3.1",
        temperature: float = 0.1,
        verbose: bool = True
    ):
        """Initialize the audit agent with Ollama"""
        
        # Initialize Ollama LLM
        self.llm = Ollama(
            model=model,
            request_timeout=120.0,
            temperature=temperature
        )
        
        self.verbose = verbose
        
        print(f"✓ {AGENT_NAME} initialized")
        print(f"✓ Using local model: {model}")
    
    def audit_invoice(
        self,
        invoice_path: Optional[str] = None,
        contract_path: Optional[str] = None,
        invoice_data: Optional[str] = None,
        contract_reference: Optional[str] = None,
    ) -> dict:
        """
        Audit an invoice against a contract using direct tool orchestration.
        """
        
        print(f"\n{'='*60}")
        print(f"Starting audit workflow...")
        print(f"{'='*60}\n")
        
        # Step 1: Get invoice data (already provided or parse file)
        if not invoice_data and invoice_path:
            # Would parse file here
            print(f"⚠️ File parsing not implemented in simple version")
            return {"error": "File parsing requires LlamaParse"}
        
        if not invoice_data:
            return {"error": "No invoice data provided"}
        
        # Step 2: Resolve contract
        print("Step 1: Resolving contract...")
        if not contract_reference:
            invoice_dict = json.loads(invoice_data)
            contract_reference = invoice_dict.get("contract_reference", "")
        
        contract_data = resolve_contract_tool(contract_reference)
        print(f"✓ Contract resolved: {contract_reference}\n")
        
        # Step 3: Price audit
        print("Step 2: Running price audit...")
        price_result = price_audit_tool(invoice_data, contract_data)
        print(f"✓ Price audit complete\n")
        if self.verbose:
            print(f"Price Audit Result:\n{price_result}\n")
        
        # Step 4: Legal audit
        print("Step 3: Running legal compliance audit...")
        legal_result = legal_audit_tool(invoice_data, contract_data)
        print(f"✓ Legal audit complete\n")
        if self.verbose:
            print(f"Legal Audit Result:\n{legal_result}\n")
        
        # Step 5: Make final judgment
        print("Step 4: Making final judgment...")
        judgment = judge_tool(price_result, legal_result)
        print(f"✓ Judgment complete\n")
        
        print(f"\n{'='*60}")
        print(f"Audit completed!")
        print(f"{'='*60}\n")
        
        return {
            "invoice_data": invoice_data,
            "contract_data": contract_data,
            "price_audit": json.loads(price_result),
            "legal_audit": json.loads(legal_result),
            "final_judgment": json.loads(judgment),
            "response": judgment
        }
    
    def chat(self, message: str) -> str:
        """
        Chat with the LLM.
        """
        response = self.llm.complete(message)
        return str(response)


# Example usage functions

def example_simple_audit():
    """Example: Simple audit with sample data"""
    
    # Initialize agent
    agent = InvoiceContractAuditAgentOllama(verbose=True)
    
    # Sample invoice data
    invoice_data = json.dumps({
        "invoice_id": "INV-2024-001",
        "vendor_name": "ABC Company",
        "date": "2024-01-15",
        "items": [
            {"name": "Item 1", "quantity": 10, "unit_price": 105.0, "total": 1050.0}
        ],
        "total_amount": 1050.0,
        "contract_reference": "CONTRACT-2024-A"
    })
    
    # Run audit
    result = agent.audit_invoice(
        invoice_data=invoice_data,
        contract_reference="CONTRACT-2024-A"
    )
    
    print("\n" + "="*60)
    print("FINAL RESULT:")
    print("="*60)
    print(result["response"])
    
    return result


def example_interactive():
    """Example: Interactive chat with agent"""
    
    # Initialize agent
    agent = InvoiceContractAuditAgentOllama(verbose=True)
    
    print("\n" + "="*60)
    print("Interactive mode - Type 'exit' to quit")
    print("="*60 + "\n")
    
    while True:
        user_input = input("You: ")
        
        if user_input.lower() in ['exit', 'quit', 'q']:
            break
        
        response = agent.chat(user_input)
        print(f"\nAgent: {response}\n")
    
    print("Session ended.")


if __name__ == "__main__":
    # Run simple example
    print("Running simple audit example with Ollama...")
    example_simple_audit()
