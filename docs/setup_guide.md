# Hướng dẫn Setup Môi trường Odoo 19 (AgriOne ERP Mini)

Tài liệu này hướng dẫn cách thiết lập môi trường phát triển (Dev Environment) cho dự án AgriOne ERP Mini sử dụng Odoo 19 phiên bản Community.

## 1. Cấu trúc Thư mục Dự án

Sau khi setup thành công, thư mục làm việc (Workspace) của bạn sẽ có cấu trúc như sau:

```text
AgriOne ERP Mini/
│
├── odoo/                   # Mã nguồn gốc của Odoo 19 (từ Github)
├── custom_addons/          # Nơi chứa các module tự code
│   └── agrione_core/       # Module cốt lõi của dự án chúng ta (Sprint 1,2,3)
├── docs/                   # Tài liệu thiết kế Blueprint, HD Setup,...
├── .venv/                  # Môi trường ảo Python (Virtual Environment)
├── .vscode/                # Cấu hình VS Code (launch.json cho Debugger)
└── odoo.conf               # File cấu hình cấu trúc database và addons path
```

## 2. Các Bước Cài Đặt (Đã được thực hiện sẵn)

AI đã tự động thực hiện các bước sau trong hệ thống của bạn:
1.  **Clone source code Odoo 19 (master/19.0)**: Mã nguồn đã được tải về thu gọn trong thư mục `odoo/`.
2.  **Tạo môi trường ảo (Virtual Environment)**: Đã được tạo tên `.venv` bằng công cụ `uv`.
3.  **Cài đặt thư viện Python (Dependencies)**: AI đã chạy `uv pip install -r odoo/requirements.txt` để cài đặt đầy đủ các thư viện cần thiết.
4.  **Tạo Cấu trúc Custom Addon**: Khởi tạo sẵn module trống `agrione_core` trong thư mục `custom_addons`.
5.  **Cấu hình Odoo (`odoo.conf`)**: Trỏ địa chỉ file addons để Odoo nhận diện cả source gốc và code tự phát triển của chúng ta.
6.  **Tạo file cấu hình Debug cho VS Code (`.vscode/launch.json`)**: Sẵn sàng để ấn F5 là chạy dự án.

## 3. Cách Khởi Động Dự Án Ngay Điểm Này

### Yêu cầu tiên quyết:
*   Bạn cần đảm bảo PostgreSQL đã được cài đặt, đang chạy ở cổng mặc định `5432` ở máy bạn.
*   Cơ sở dữ liệu sẽ kết nối bằng user `odoo` và password `odoo123`.

### Phương pháp 1: Chạy bằng dòng lệnh (Terminal)

1. Mở Terminal tại gốc thư mục dự án `AgriOne ERP Mini`.
2. Kích hoạt môi trường ảo:
   ```bash
   source .venv/bin/activate
   ```
3. Chạy lệnh start server:
   ```bash
   python odoo/odoo-bin -c odoo.conf -d agrione_db -i agrione_core
   ```
   *Giải thích Command:* `-c` dùng file config đã tạo, `-d` dùng tạo database tên `agrione_db` (nếu chưa có), và `-i` để cài đặt (`install`) module chúng ta vừa khởi tạo.

### Phương pháp 2: Chạy bằng VS Code Debugger (Khuyên dùng)

Vì AI đã khởi tạo sẵn `.vscode/launch.json`, bạn có thể theo quy trình sau:
1. Mở toàn bộ thư mục `AgriOne ERP Mini` trên VS Code.
2. Di chuyển chuột sang thanh điều hướng **Run and Debug** của VS Code (Gõ phím tắt `Ctrl + Shift + D` hệ Linux/Windows, hoặc `Cmd + Shift + D` trên Mac).
3. Ấn nút "Play" xanh lá cây có chữ **"Odoo 19: AgriOne ERP Mini"**. 
4. Hệ thống sẽ ngay lập tức tự cấu hình terminal, load config và chạy server. 
5. Lúc này code lỗi ở dòng nào cũng sẽ dừng lại và hiển thị chi tiết biến để bạn gỡ lỗi.

### Mở Giao diện Quản trị Odoo
1. Mở trình duyệt và truy cập: `http://localhost:8069`
2. Đăng nhập bằng tài khoản: Tùy ý bạn setup ở màn hình Welcome, hoặc mặc định `admin` / `admin`.

---

> *Bây giờ bạn đã sẵn sàng bắt tay vào code các Model Odoo (`farm.batch`, `product.template`) theo mô tả tại **Sprint 1 Blueprint**!*
