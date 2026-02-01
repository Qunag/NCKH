"""Agent audit hóa đơn từ ảnh/PDF sử dụng LlamaParse"""
from agent_ollama import InvoiceContractAuditAgentOllama
from tools import parse_document_tool, extract_structured_data_tool
import json

def audit_from_image_or_pdf(file_path: str, contract_reference: str):
    """
    Audit hóa đơn từ ảnh hoặc PDF
    
    Args:
        file_path: Đường dẫn đến file ảnh/PDF hóa đơn
        contract_reference: Mã hợp đồng để kiểm tra
    
    Returns:
        Kết quả audit
    """
    
    print("="*70)
    print("AUDIT HÓA ĐƠN TỪ ẢNH/PDF")
    print("="*70)
    print(f"File: {file_path}")
    print(f"Contract: {contract_reference}\n")
    
    # Bước 1: Parse file ảnh/PDF bằng LlamaParse
    print("📄 Bước 1: Parsing ảnh/PDF với LlamaParse...")
    parsed_text = parse_document_tool(file_path, doc_type="invoice")
    
    if parsed_text.startswith("Error"):
        print(f"❌ {parsed_text}")
        return {"error": parsed_text}
    
    print("✓ Parse thành công!\n")
    print(f"Nội dung:\n{parsed_text[:500]}...\n")  # In 500 ký tự đầu
    
    # Bước 2: Trích xuất dữ liệu structured từ text
    print("🔍 Bước 2: Trích xuất dữ liệu structured...")
    invoice_json = extract_structured_data_tool(parsed_text, data_type="invoice")
    print("✓ Trích xuất thành công!\n")
    print(f"Invoice data:\n{invoice_json}\n")
    
    # Bước 3: Chạy audit
    print("🔎 Bước 3: Chạy audit...")
    agent = InvoiceContractAuditAgentOllama(verbose=True)
    
    result = agent.audit_invoice(
        invoice_data=invoice_json,
        contract_reference=contract_reference
    )
    
    print("\n" + "="*70)
    print("📊 KẾT QUẢ CUỐI CÙNG")
    print("="*70)
    print(f"Status: {result['final_judgment']['final_status']}")
    print(f"Recommendation: {result['final_judgment']['recommendation']}")
    print(f"Issues: {result['final_judgment']['issues_summary']}")
    print(f"Warnings: {result['final_judgment']['warnings_summary']}")
    
    return result


# ============ VÍ DỤ SỬ DỤNG ============

if __name__ == "__main__":
    import os
    
    # Kiểm tra xem có file nào trong folder invoices không
    invoices_folder = "data/invoices"
    
    if not os.path.exists(invoices_folder):
        os.makedirs(invoices_folder, exist_ok=True)
    
    files = [f for f in os.listdir(invoices_folder) if f.endswith(('.pdf', '.png', '.jpg', '.jpeg'))]
    
    if files:
        print(f"Tìm thấy {len(files)} file trong {invoices_folder}:")
        for i, file in enumerate(files, 1):
            print(f"  {i}. {file}")
        
        print("\n" + "="*70)
        print("Bạn có thể audit bất kỳ file nào bằng:")
        print("="*70)
        print(f"result = audit_from_image_or_pdf('data/invoices/{files[0]}', 'CONTRACT-2024-A')")
        print("\nHoặc chạy ngay:")
        
        # Uncomment dòng dưới để auto-audit file đầu tiên
        # result = audit_from_image_or_pdf(
        #     f"data/invoices/{files[0]}", 
        #     "CONTRACT-2024-A"
        # )
    else:
        print("="*70)
        print("📁 HƯỚNG DẪN: Upload ảnh hóa đơn")
        print("="*70)
        print(f"\n1. Đưa file ảnh/PDF hóa đơn vào folder: {invoices_folder}/")
        print("   - Hỗ trợ: .pdf, .png, .jpg, .jpeg")
        print("\n2. Chạy lại script này hoặc:")
        print("\n   from audit_from_image import audit_from_image_or_pdf")
        print("   result = audit_from_image_or_pdf('data/invoices/invoice.pdf', 'CONTRACT-2024-A')")
        print("\n3. Agent sẽ tự động:")
        print("   ✓ Parse ảnh/PDF bằng LlamaParse")
        print("   ✓ Trích xuất thông tin hóa đơn")
        print("   ✓ So sánh với hợp đồng")
        print("   ✓ Đưa ra quyết định APPROVED/REJECTED")
        print("\n" + "="*70)
        print("⚠️  LƯU Ý: Cần có LLAMA_CLOUD_API_KEY trong file .env")
        print("   Lấy API key tại: https://cloud.llamaindex.ai/api-key")
        print("="*70)
