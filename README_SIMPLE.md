# 🤖 Hệ Thống Audit Hóa Đơn - Hợp Đồng

Audit tự động hóa đơn so với hợp đồng bằng AI.

## 🚀 Chạy ngay

```powershell
.\.venv\Scripts\python.exe run.py
```

## 📋 Cách sử dụng

### Bước 1: Chuẩn bị files

**Contract (Hợp đồng):**
- File JSON: `data/contracts.json`
- Hoặc nhập Contract ID

**Invoice (Hóa đơn):**
- PDF: `data/invoices/invoice.pdf`
- Ảnh: `data/invoices/invoice.jpg`
- JSON: `data/invoices/invoice.json`

### Bước 2: Chạy chương trình

```powershell
.\.venv\Scripts\python.exe run.py
```

### Bước 3: Nhập thông tin

```
Chọn [1] File JSON hoặc [2] Contract ID: 2
Nhập Contract ID: CONTRACT-2024-A

Đường dẫn file invoice: data/invoices/free-invoice-template-02.webp
```

### Bước 4: Xem kết quả

```
✅ Trạng thái: APPROVED
❌ Trạng thái: REJECTED
⚠️  Trạng thái: APPROVED_WITH_CONDITIONS
```

## 📁 Cấu trúc files

```
.
├── run.py                    # Chương trình chính - CHẠY FILE NÀY
├── agent_ollama.py           # Agent xử lý (dùng Ollama local)
├── tools.py                  # Các công cụ audit
├── config.py                 # Cấu hình
├── .env                      # API keys
│
├── data/
│   ├── contracts.json        # Hợp đồng mẫu
│   └── invoices/            # Đặt ảnh/PDF hóa đơn vào đây
│       └── invoice.pdf
│
└── outputs/                 # Kết quả audit được lưu vào đây
    └── audit_result_xxx.json
```

## ⚙️ Cấu hình

### File .env

```
LLAMA_CLOUD_API_KEY=llx-xxx...   # Để parse ảnh/PDF
```

Lấy API key: https://cloud.llamaindex.ai/api-key

### Ollama (đã cài)

Model hiện tại: `llama3.1`

## 📊 Kết quả audit

Agent sẽ kiểm tra:
- ✅ Giá khớp hợp đồng
- ✅ Vendor đúng
- ✅ Ngày trong thời hạn
- ✅ Điều khoản pháp lý

Kết quả:
- **APPROVED**: Hóa đơn hợp lệ
- **REJECTED**: Có lỗi, từ chối
- **APPROVED_WITH_CONDITIONS**: Chấp nhận nhưng có cảnh báo

## 🔧 Các files chính

- **run.py** - Chạy file này
- **agent_ollama.py** - Logic agent
- **tools.py** - Các công cụ audit
- **audit_from_image.py** - Parse ảnh/PDF (nếu cần)

## 💡 Ví dụ nhanh

```powershell
# Audit với contract JSON và invoice ảnh
.\.venv\Scripts\python.exe run.py

# Nhập:
# 1. Contract: chọn 1 → nhập: data/contracts.json
# 2. Invoice: nhập: data/invoices/free-invoice-template-02.webp
```

## ❓ Troubleshooting

**Lỗi: Ollama không chạy**
```powershell
ollama serve
```

**Lỗi: Parse ảnh thất bại**
- Kiểm tra LLAMA_CLOUD_API_KEY trong .env
- Đảm bảo có credit trong LlamaCloud

---

**Chỉ cần chạy:** `run.py` 🚀
