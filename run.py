"""
Invoice-Contract Audit System
Nhập file contract và invoice để kiểm tra tự động
"""
from agent_ollama import InvoiceContractAuditAgentOllama
from tools import parse_document_tool
import json
import os

def audit_system():
    """Hệ thống audit chính"""
    
    print("\n" + "="*70)
    print("  🤖 HỆ THỐNG AUDIT HÓA ĐƠN - HỢP ĐỒNG")
    print("="*70)
    
    # Input: Contract file hoặc contract ID
    print("\n📋 BƯỚC 1: Nhập thông tin hợp đồng")
    print("-"*70)
    contract_option = input("Chọn [1] File JSON hoặc [2] Contract ID: ").strip()
    
    contract_data = None
    if contract_option == "1":
        contract_file = input("Đường dẫn file contract (JSON/PDF/ảnh): ").strip()
        if os.path.exists(contract_file):
            file_ext = os.path.splitext(contract_file)[1].lower()
            
            if file_ext == '.json':
                # Đọc trực tiếp từ JSON
                try:
                    with open(contract_file, 'r', encoding='utf-8') as f:
                        all_contracts = json.load(f)
                        if len(all_contracts) == 1:
                            contract_data = json.dumps(list(all_contracts.values())[0])
                        else:
                            print("\nCác contract có sẵn:")
                            for cid in all_contracts.keys():
                                print(f"  - {cid}")
                            contract_id = input("Chọn Contract ID: ").strip()
                            contract_data = json.dumps(all_contracts[contract_id])
                    print("✓ Đọc file JSON thành công")
                except json.JSONDecodeError as e:
                    print(f"❌ Lỗi: File không đúng định dạng JSON")
                    print(f"   Chi tiết: {str(e)}")
                    return
            else:
                # Parse ảnh/PDF thành JSON
                print(f"🔍 Đang parse contract từ {file_ext} file...")
                parsed_text = parse_document_tool(contract_file, "contract")
                
                if parsed_text.startswith("Error"):
                    print(f"❌ {parsed_text}")
                    return
                
                print("✓ Parse thành công")
                print(f"Nội dung: {parsed_text[:200]}...\n")
                
                # Trích xuất structured data
                from tools import extract_structured_data_tool
                contract_data = extract_structured_data_tool(parsed_text, "contract")
                print("✓ Trích xuất dữ liệu contract thành công")
        else:
            print(f"❌ Không tìm thấy file: {contract_file}")
            return
    else:
        contract_id = input("Nhập Contract ID (ví dụ: CONTRACT-2024-A): ").strip()
    
    # Input: Invoice file
    print("\n📄 BƯỚC 2: Nhập file hóa đơn")
    print("-"*70)
    invoice_file = input("Đường dẫn file invoice (PDF/ảnh/JSON): ").strip()
    
    if not os.path.exists(invoice_file):
        print(f"❌ Không tìm thấy file: {invoice_file}")
        return
    
    # Parse invoice
    print("\n🔍 Đang xử lý hóa đơn...")
    print("-"*70)
    
    invoice_data = None
    file_ext = os.path.splitext(invoice_file)[1].lower()
    
    if file_ext == '.json':
        # Đọc trực tiếp từ JSON
        with open(invoice_file, 'r', encoding='utf-8') as f:
            invoice_data = json.dumps(json.load(f))
        print("✓ Đọc file JSON thành công")
    else:
        # Parse ảnh/PDF
        print(f"Parsing {file_ext} file...")
        parsed_text = parse_document_tool(invoice_file, "invoice")
        
        if parsed_text.startswith("Error"):
            print(f"❌ {parsed_text}")
            return
        
        print("✓ Parse thành công")
        print(f"Nội dung: {parsed_text[:200]}...\n")
        
        # Trích xuất structured data (simplified)
        from tools import extract_structured_data_tool
        invoice_data = extract_structured_data_tool(parsed_text, "invoice")
        print("✓ Trích xuất dữ liệu thành công")
    
    # Khởi tạo agent
    print("\n🤖 Khởi tạo Agent...")
    agent = InvoiceContractAuditAgentOllama(verbose=False)
    
    # Chạy audit
    print("\n🔎 Đang audit...")
    print("="*70)
    
    result = agent.audit_invoice(
        invoice_data=invoice_data,
        contract_reference=contract_id if contract_option == "2" else None
    )
    
    # Hiển thị kết quả
    print("\n" + "="*70)
    print("  📊 KẾT QUẢ AUDIT")
    print("="*70)
    
    judgment = result['final_judgment']
    
    # Status với màu
    status = judgment['final_status']
    if status == "APPROVED":
        status_icon = "✅"
    elif status == "REJECTED":
        status_icon = "❌"
    else:
        status_icon = "⚠️"
    
    print(f"\n{status_icon} Trạng thái: {status}")
    print(f"💡 Khuyến nghị: {judgment['recommendation']}")
    
    # Issues
    if judgment['issues_summary']:
        print(f"\n❌ Vấn đề phát hiện ({judgment['total_issues']}):")
        for i, issue in enumerate(judgment['issues_summary'], 1):
            print(f"   {i}. {issue}")
    
    # Warnings
    if judgment['warnings_summary']:
        print(f"\n⚠️  Cảnh báo ({judgment['total_warnings']}):")
        for i, warning in enumerate(judgment['warnings_summary'], 1):
            print(f"   {i}. {warning}")
    
    # Details
    print(f"\n📈 Chi tiết:")
    print(f"   - Price Audit: {result['price_audit']['status']}")
    print(f"   - Legal Audit: {result['legal_audit']['status']}")
    print(f"   - Discrepancies: {result['price_audit']['details']['total_discrepancies']}")
    
    # Lưu kết quả
    save = input("\n💾 Lưu kết quả vào file? (y/n): ").strip().lower()
    if save == 'y':
        output_file = f"outputs/audit_result_{judgment['timestamp'].replace(':', '-')}.json"
        os.makedirs("outputs", exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"✓ Đã lưu: {output_file}")
    
    print("\n" + "="*70)
    print("✅ Hoàn tất!")
    print("="*70)


if __name__ == "__main__":
    try:
        audit_system()
        
        # Hỏi có muốn chạy tiếp không
        while True:
            again = input("\n🔄 Audit hóa đơn khác? (y/n): ").strip().lower()
            if again != 'y':
                break
            audit_system()
        
        print("\n👋 Cảm ơn đã sử dụng!")
        
    except KeyboardInterrupt:
        print("\n\n👋 Đã dừng!")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
