"""Invoice-Contract Audit Agent using LlamaIndex OpenAI Agent"""
from llama_index.agent.openai import OpenAIAgent
from llama_index.llms.openai import OpenAI
from llama_index.core.tools import FunctionTool, BaseTool
from typing import Optional, cast, List
import json

from config import OPENAI_API_KEY, LLM_MODEL, TEMPERATURE, AGENT_NAME, AGENT_DESCRIPTION
from tools import create_agent_tools


class InvoiceContractAuditAgent:
    """
    Single agent that handles the entire invoice-contract audit workflow.
    Uses LLM reasoning to orchestrate tool calls in the correct order.
    """
    
    def __init__(
        self,
        llm_model: str = LLM_MODEL,
        temperature: float = TEMPERATURE,
        verbose: bool = True
    ):
        """Initialize the audit agent"""
        
        # Initialize LLM
        self.llm = OpenAI(
            api_key=OPENAI_API_KEY,
            model=llm_model,
            temperature=temperature
        )
        
        # Create tools
        self.tools = create_agent_tools()
        
        # Create OpenAI Agent
        self.agent = OpenAIAgent.from_tools(
            tools=cast(List[BaseTool], self.tools),
            llm=self.llm,
            verbose=verbose,
            system_prompt=self._create_system_prompt()
        )
        
        print(f"✓ {AGENT_NAME} initialized with {len(self.tools)} tools")
    
    def _create_system_prompt(self) -> str:
        """Create system prompt for the agent"""
        return f"""You are the {AGENT_NAME}.

{AGENT_DESCRIPTION}

Your workflow:
1. **Parse documents**: Use parse_tool to parse invoice and contract documents
2. **Extract data**: Use extract_tool to extract structured data from parsed text
3. **Resolve contract**: Use resolve_contract to get contract details if needed
4. **Price audit**: Use price_audit to check invoice prices against contract
5. **Legal audit**: Use legal_audit to verify legal compliance
6. **Make judgment**: Use judge to make final decision based on all audits

IMPORTANT GUIDELINES:
- Always follow the workflow steps in order
- Gather all necessary information before making judgments
- Be thorough in your analysis
- Clearly explain any issues found
- Provide actionable recommendations
- If any step fails, explain why and suggest next steps

Tools available:
- parse_tool: Parse documents (PDF, DOCX, etc.)
- extract_tool: Extract structured JSON data
- resolve_contract: Get contract information
- price_audit: Audit prices against contract
- legal_audit: Check legal compliance
- judge: Make final approval/rejection decision

Your goal is to provide accurate, comprehensive audit results.
"""
    
    def audit_invoice(
        self,
        invoice_path: Optional[str] = None,
        contract_path: Optional[str] = None,
        invoice_data: Optional[str] = None,
        contract_reference: Optional[str] = None,
        query: Optional[str] = None
    ) -> dict:
        """
        Audit an invoice against a contract.
        
        Args:
            invoice_path: Path to invoice file
            contract_path: Path to contract file
            invoice_data: Pre-extracted invoice JSON data
            contract_reference: Contract reference ID
            query: Custom query for the agent
        
        Returns:
            Dictionary with audit results
        """
        
        # Build query for agent
        if query:
            agent_query = query
        else:
            parts = ["Please audit the following invoice:"]
            
            if invoice_path:
                parts.append(f"Invoice file: {invoice_path}")
            if invoice_data:
                parts.append(f"Invoice data: {invoice_data}")
            if contract_path:
                parts.append(f"Contract file: {contract_path}")
            if contract_reference:
                parts.append(f"Contract reference: {contract_reference}")
            
            parts.append("\nPerform a complete audit including price verification and legal compliance check, then provide your final judgment.")
            
            agent_query = "\n".join(parts)
        
        print(f"\n{'='*60}")
        print(f"Starting audit workflow...")
        print(f"{'='*60}\n")
        
        # Run agent
        response = self.agent.chat(agent_query)
        
        print(f"\n{'='*60}")
        print(f"Audit completed!")
        print(f"{'='*60}\n")
        
        return {
            "query": agent_query,
            "response": str(response),
            "agent_thoughts": self._extract_agent_thoughts(response)
        }
    
    def _extract_agent_thoughts(self, response) -> list:
        """Extract agent's reasoning steps"""
        # This would extract the thought process from ReAct agent
        # For now, return simple info
        return ["Agent completed audit workflow"]
    
    def chat(self, message: str) -> str:
        """
        Chat with the agent for custom queries.
        
        Args:
            message: User message/query
        
        Returns:
            Agent's response
        """
        response = self.agent.chat(message)
        return str(response)
    
    def reset(self):
        """Reset agent's conversation history"""
        self.agent = OpenAIAgent.from_tools(
            tools=cast(List[BaseTool], self.tools),
            llm=self.llm,
            verbose=True,
            system_prompt=self._create_system_prompt()
        )
        print("✓ Agent conversation history reset")


# Example usage functions

def example_simple_audit():
    """Example: Simple audit with sample data"""
    
    # Initialize agent
    agent = InvoiceContractAuditAgent(verbose=True)
    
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


def example_file_audit():
    """Example: Audit from actual files"""
    
    # Initialize agent
    agent = InvoiceContractAuditAgent(verbose=True)
    
    # Run audit with file paths
    result = agent.audit_invoice(
        invoice_path="data/invoices/invoice_001.pdf",
        contract_path="data/contracts/contract_A.pdf"
    )
    
    print("\n" + "="*60)
    print("FINAL RESULT:")
    print("="*60)
    print(result["response"])
    
    return result


def example_interactive():
    """Example: Interactive chat with agent"""
    
    # Initialize agent
    agent = InvoiceContractAuditAgent(verbose=True)
    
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
    print("Running simple audit example...")
    example_simple_audit()
