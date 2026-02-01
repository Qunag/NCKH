# Invoice-Contract Audit Agent

Một agent thông minh sử dụng LlamaIndex để audit hóa đơn so với hợp đồng, kiểm tra giá cả, tuân thủ pháp lý và đưa ra quyết định cuối cùng.

## 🏗 Kiến trúc

```
User / System
     │
     ▼
┌─────────────────────────────┐
│ Invoice–Contract Audit Agent│  ← 1 agent duy nhất
│                             │
│  LLM Reasoning (GPT-4)      │
│  ├─ call parse_tool         │  Parse tài liệu PDF/DOCX
│  ├─ call extract_tool       │  Trích xuất dữ liệu structured
│  ├─ call resolve_contract   │  Lấy thông tin hợp đồng
│  ├─ call price_audit        │  Kiểm tra giá
│  ├─ call legal_audit        │  Kiểm tra pháp lý
│  └─ call judge              │  Đưa ra quyết định
│                             │
└─────────────────────────────┘
```

## 🚀 Cài đặt

### 1. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

Hoặc cài đặt thủ công:
```bash
pip install llama-index llama-index-llms-openai llama-parse pydantic qdrant-client python-dotenv
```

### 2. Cấu hình API Keys

Tạo file `.env` từ template:
```bash
cp .env.example .env
```

Chỉnh sửa `.env` và thêm API keys:
```env
OPENAI_API_KEY=sk-...
LLAMA_CLOUD_API_KEY=llx-...
```

**Lấy API Keys:**
- OpenAI: https://platform.openai.com/api-keys
- LlamaCloud: https://cloud.llamaindex.ai/api-key

## 📖 Sử dụng

### Cách 1: Chạy menu tương tác

```bash
python main.py
```

Menu sẽ hiển thị:
- Option 1: Chạy ví dụ với dữ liệu mẫu
- Option 2: Audit từ file thực
- Option 3: Chat tương tác với agent
- Option 4: Thoát

### Cách 2: Sử dụng trong code

```python
from agent import InvoiceContractAuditAgent
import json

# Khởi tạo agent
agent = InvoiceContractAuditAgent(verbose=True)

# Cách 1: Audit với dữ liệu có sẵn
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

result = agent.audit_invoice(
    invoice_data=invoice_data,
    contract_reference="CONTRACT-2024-A"
)
print(result["response"])

# Cách 2: Audit từ file
result = agent.audit_invoice(
    invoice_path="data/invoices/invoice_001.pdf",
    contract_path="data/contracts/contract_A.pdf"
)

# Cách 3: Chat tự do
response = agent.chat("Hãy giải thích quy trình audit")
print(response)
```

## 🔧 Cấu trúc Project

```
.
├── agent.py              # Agent chính với ReAct reasoning
├── tools.py              # Định nghĩa 6 tools cho agent
├── config.py             # Cấu hình và API keys
├── main.py               # Entry point với menu
├── requirements.txt      # Python dependencies
├── .env.example          # Template cho environment variables
├── .env                  # API keys (tạo từ .env.example)
│
├── data/
│   ├── invoices/        # Thư mục chứa hóa đơn PDF/DOCX
│   └── contracts/       # Thư mục chứa hợp đồng PDF/DOCX
│
└── outputs/             # Kết quả audit
```

## 🛠 Các Tools của Agent

1. **parse_tool**: Parse tài liệu PDF/DOCX bằng LlamaParse
2. **extract_tool**: Trích xuất dữ liệu structured (JSON) từ text
3. **resolve_contract**: Lấy thông tin hợp đồng từ database/vector store
4. **price_audit**: So sánh giá trong hóa đơn vs hợp đồng
5. **legal_audit**: Kiểm tra tuân thủ pháp lý (thời hạn, vendor, clauses)
6. **judge**: Đưa ra quyết định cuối cùng (APPROVED/REJECTED/WITH_CONDITIONS)

## 🔄 Workflow

1. Agent nhận yêu cầu audit từ user
2. LLM reasoning quyết định gọi tools theo thứ tự:
   - Parse documents (nếu cần)
   - Extract structured data
   - Resolve contract info
   - Run price audit
   - Run legal audit
   - Make final judgment
3. Agent trả về kết quả chi tiết với recommendation

## 📊 Output Example

```json
{
  "final_status": "REJECTED",
  "recommendation": "Invoice REJECTED due to discrepancies and issues",
  "total_issues": 2,
  "issues_summary": [
    "Price mismatch for 'Item 1': Invoice=$105, Contract=$100",
    "Invoice date outside contract validity period"
  ],
  "price_audit_status": "FAIL",
  "legal_audit_status": "FAIL"
}
```

## 🎯 Tính năng

✅ Single agent architecture với ReAct reasoning  
✅ Tự động orchestrate nhiều tools  
✅ Parse PDF/DOCX với LlamaParse  
✅ Structured data extraction  
✅ Price & legal compliance audit  
✅ Final judgment với recommendations  
✅ Interactive chat mode  
✅ Verbose mode để theo dõi agent reasoning  

## 🔐 Bảo mật

- Không commit file `.env` (đã có trong .gitignore)
- API keys được load từ environment variables
- Sensitive data không được log ra console

## 📝 Notes

- Tools trong `tools.py` hiện đang dùng dữ liệu mẫu
- Trong production, bạn cần:
  - Kết nối database thực để lưu contracts
  - Sử dụng vector store (Qdrant) để semantic search
  - Cải thiện extraction logic với LLM structured output
  - Thêm error handling và logging

## 🤝 Đóng góp

Contributions are welcome! Feel free to submit issues or pull requests.

## 📄 License

MIT
