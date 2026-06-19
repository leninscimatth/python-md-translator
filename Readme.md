# Markdown Translator Pro (Vietnamese)

**Markdown Translator Pro** là ứng dụng dịch tự động các tệp Markdown (.md) sang tiếng Việt, tích hợp giao diện đồ họa (GUI) với **CustomTkinter**. Phần mềm bảo toàn các thành phần đặc biệt như công thức toán LaTeX, mã nguồn, thẻ HTML, bảng biểu và các thuật ngữ chuyên ngành (từ điển cấm dịch). Đồng thời, nó áp dụng thuật toán ngắt dòng thông minh (Context-Aware Line Breaking) để tối ưu hiển thị văn bản dịch.

## ✨ Tính năng nổi bật

- **Bảo toàn cấu trúc Markdown**:
  - Giữ nguyên công thức toán học `$...$` (inline) và `$$...$$` (block).
  - Giữ nguyên khối mã ` ```...``` ` và mã inline `` `...` ``.
  - Giữ nguyên các thẻ HTML, lệnh LaTeX, liên kết URL.
  - Giữ nguyên bảng (table) và danh sách (list).
- **Từ điển cấm dịch (Do Not Translate – DNT)**: Cho phép người dùng nhập danh sách từ/ cụm từ không bị dịch (ví dụ: API, OpenAI, JSON, C#). Các từ này sẽ được “khóa” và phục hồi nguyên bản sau dịch.
- **Dịch đa luồng**: Hỗ trợ dịch hàng loạt các đoạn văn bản một cách đồng thời, tăng tốc độ xử lý.
- **Ngắt dòng thông minh (Context-Aware)**:
  - Câu ≤ 20 từ: được gộp vào dòng hiện tại (tối đa 23 từ).
  - Câu 21 – 27 từ: buộc đứng một dòng riêng.
  - Câu > 27 từ: tự động tách dựa trên dấu phẩy, chấm phẩy, hai chấm.
- **Giao diện thân thiện**: Xây dựng bằng CustomTkinter, hỗ trợ chế độ sáng/tối.

## 🛠 Cài đặt

### Yêu cầu hệ thống
- Python 3.8 trở lên
- Pip (trình quản lý gói Python)

### Các bước cài đặt

1. **Clone hoặc tải mã nguồn** về máy:
   ```bash
   git clone <repository-url>
   cd python-md-translator
   ```

2. **Tạo môi trường ảo (khuyến nghị)**:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/Mac
   venv\Scripts\activate         # Windows
   ```

3. **Cài đặt các thư viện phụ thuộc**:
   ```bash
   pip install -r requirements.txt
   ```

   Nội dung `requirements.txt`:
   ```
   customtkinter>=5.2.0
   deep-translator>=1.11.4
   regex>=2023.12.20
   ```

## 🚀 Hướng dẫn sử dụng

### 1. Chạy ứng dụng
- **Cách 1**: Chạy trực tiếp file `main.py`:
  ```bash
  python main.py
  ```
- **Cách 2** (Windows): Nhấp đúp vào file `RunTranslator.bat` (đảm bảo đường dẫn trong file đúng với thư mục dự án).

### 2. Giao diện chính
- **Bên trái**: Chọn tệp Markdown, cài đặt hậu tố tên tệp đầu ra, chọn thư mục lưu, nhập từ cấm dịch.
- **Bên phải**: Hiển thị tiến trình và log, nút bắt đầu dịch.

### 3. Các bước thực hiện
1. **Chọn tệp nguồn**: Nhấn nút *“Chọn Tệp Markdown...”* và chọn một hoặc nhiều tệp `.md`.
2. **Thiết lập đầu ra**:
   - **Hậu tố tên tệp**: Mặc định là `_vi`, bạn có thể thay đổi (ví dụ: `_translated`).
   - **Lưu cùng thư mục nguồn**: Nếu bật, file dịch sẽ được lưu cùng vị trí với file gốc. Nếu không, bạn phải chọn thư mục đích bằng nút *“Chọn Thư Mục Lưu...”*.
3. **Nhập từ cấm dịch** (DNT): Trong khung *“Từ điển cấm dịch”*, mỗi từ/cụm từ một dòng. Mặc định đã có một số từ thông dụng.
4. **Bắt đầu dịch**: Nhấn nút **“BẮT ĐẦU DỊCH”**. Quá trình dịch diễn ra nền (multi-threading). Log sẽ hiển thị tiến trình và kết quả.
5. **Kiểm tra kết quả**: Sau khi hoàn tất, file dịch sẽ được tạo với hậu tố đã đặt.

### 4. Công cụ kiểm thử (Verify)
Dự án cung cấp script `verify_translator.py` để chạy thử dịch với file mẫu `test_sample.md` và kiểm tra các quy tắc:
- Bảo toàn LaTeX, HTML.
- Từ cấm dịch không bị dịch.
- Quy tắc ngắt dòng.

Chạy:
```bash
python verify_translator.py
```

Kết quả sẽ được ghi vào `test_sample_vi.md` và hiển thị báo cáo kiểm tra trên terminal.

## 📁 Cấu trúc thư mục dự án

```
python-md-translator/
│
├── main.py                 # Ứng dụng GUI (CustomTkinter)
├── translator_core.py      # Xử lý dịch chính: Masking, dịch đa luồng, tái cấu trúc
├── formatting.py           # Hàm đếm từ, tách câu, ngắt dòng thông minh
├── requirements.txt        # Danh sách thư viện cần cài đặt
├── RunTranslator.bat       # Script chạy ứng dụng trên Windows
├── verify_translator.py    # Script kiểm thử toàn bộ quy trình
├── test_sample.md          # Tệp Markdown mẫu để kiểm thử
└── test_sample_vi.md       # Kết quả dịch mẫu (tự động tạo khi chạy verify)
```

## ⚠️ Lưu ý

- **Kết nối Internet**: `deep-translator` sử dụng Google Translate API, yêu cầu kết nối mạng.
- **Giới hạn ký tự**: Mỗi lô dịch tối đa khoảng 2500 ký tự để tránh lỗi Google Translate. Nếu lô lớn hơn, hệ thống tự động chia nhỏ.
- **Từ cấm dịch**: Nên nhập các từ viết đúng chính tả, có phân biệt chữ hoa/thường (mặc định dùng regex không phân biệt hoa thường).
- **Giao diện**: Hỗ trợ chế độ sáng/tối, có thể chuyển đổi qua công tắc ở góc trên bên phải.

## 🧪 Phát triển & Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng tạo pull request hoặc issue trên repository.

## 📝 Giấy phép

Dự án được phân phối dưới giấy phép MIT.

---

**Chúc bạn sử dụng phần mềm hiệu quả!** Nếu có thắc mắc, hãy liên hệ qua email hoặc tạo issue trên GitHub.
