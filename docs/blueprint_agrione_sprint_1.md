# Blueprint: AgriOne ERP Mini - Sprint 1
## Core Flow: Master Data & Inventory (Dữ liệu nền tảng & Luồng Kho)

### 1. Mục tiêu Sprint 1
Sprint 1 tập trung vào việc thiết lập móng nhà cho AgriOne bằng cách cấu hình **Dữ liệu nền tảng (Master Data)** và chuẩn hóa **Luồng quản lý kho (Inventory Flow)**. Mục đích là để hệ thống ghi nhận được định danh của các nguyên vật liệu/con giống, và theo dõi được vòng đời từ lúc mua về trang trại cho đến khi xuất ra khu vực nuôi trồng.

---

### 2. Kiến trúc Data Model (Odoo ORM)

Để bám sát quy trình nông nghiệp mà không làm phức tạp hóa hệ thống quá sớm, chúng ta sẽ **kế thừa (inherit)** các model có sẵn của Odoo thay vì tạo mới hoàn toàn từ đầu.

#### 2.1. Phân loại Sản phẩm (Product Category)
Mọi tài sản lưu động trong trang trại cần được phân loại rõ ràng để logic kho và kế toán hạch toán đúng:
*   `product.category`: Tạo cấu trúc phân nhóm:
    *   **All / Nông nghiệp** (Agriculture)
        *   **Vật tư** (Supplies): Phân bón, thức ăn chăn nuôi, thuốc thú y. (Định khung tài khoản: Chi phí trả trước / Chi phí nguyên vật liệu).
        *   **Giống** (Seeds/Breeds): Hạt giống, heo giống, cá giống. (Định khung tài khoản: Nguyên vật liệu).
        *   **Thành phẩm** (Finished Goods): Nông sản thu hoạch, vật nuôi xuất chuồng. (Định khung tài khoản: Thành phẩm, Giá vốn, Doanh thu).

#### 2.2. Product Template (`product.template`)
Kế thừa `product.template` để bổ sung các thuộc tính đặc thù của ngành nông nghiệp:
*   **Kế thừa model:** `inherit = 'product.template'`
*   **Trường bổ sung (New Fields):**
    *   `x_agri_type` (Selection): Phân loại nhanh (`supply`, `seed`, `finished_good`).
    *   `x_storage_conditions` (Char): Điều kiện bảo quản (Ví dụ: "Kho lạnh < 5 độ", "Nơi khô ráo").
    *   `x_active_ingredient` (Char): Dành riêng cho vật tư (ví dụ: NPK 20-20-15, Vaccine LMLM).

#### 2.3. Cấu trúc Kho bãi (`stock.location`)
Đây là điểm khác biệt lớn nhất giữa Nông nghiệp và Thương mại. Cần định nghĩa rõ "Kho chứa" và "Nơi sản xuất":
*   **Kho Tổng (Kho Vật tư - Internal Location):** Nơi chứa thức ăn, phân bón vừa mua về khỏi nắng mưa. Danh pháp: `WH/Stock/VatTu`.
*   **Khu vực Nuôi trồng (Farm Zone - Internal / Production Location):** Thực địa nơi gieo trồng/chăn nuôi. Khi vật tư được xuất từ Kho Tổng ra đây, nó được tính là "Đang đưa vào sử dụng" (WIP - Work in Progress). Danh pháp: `WH/Farm_Zone/Chuong_A` hoặc `WH/Farm_Zone/Lo_Dat_01`.
*   *(Kế thừa)* `stock.location`: Thêm field boolean `x_is_farm_zone` để dễ dàng filter khi code logic xuất/nhập vật tư ở Sprint 2.

---

### 3. Quy trình Vận hành (Workflow Mapping)

#### Luồng 1: Mua mới Vật tư & Giống (Procurement)
1.  **Tạo PO (Purchase Order):** Chủ trang trại tạo đơn mua 100 bao cám và 50 con heo giống từ Nhà Cung Cấp.
2.  **Xác nhận PO:** Hệ thống tự động sinh ra một phiếu Nhập Kho (Receipt - `stock.picking`).
3.  **Nhận hàng (Receipt):** Thủ kho xác nhận số lượng thực tế nhận được. Trạng thái hàng hóa chuyển vào `WH/Stock`. Lô giống được gán tự động mã Lot/Serial để truy xuất nguồn gốc.

#### Luồng 2: Điều chuyển ra Trang trại (Internal Transfer / Farm Provisioning)
1.  **Lập phiếu Xuất Kho Nội Bộ (Internal Transfer):** Chuyển 10 bao cám từ `WH/Stock/VatTu` sang `WH/Farm_Zone/Chuong_A`.
2.  **Mục đích:** Đảm bảo tồn kho tại hệ thống luôn khớp thủ công. Vật tư ở `WH/Farm_Zone` sẽ sẵn sàng chờ Sprint 2 để "Tiêu hao" (Consume) vào chi phí của lứa nuôi.

---

### 4. Danh sách Công việc cho Lập trình viên (Task List)

**Task 1: Cài đặt và Tùy biến Core Modules**
*   [ ] Tạo module mới: `agrione_core`.
*   [ ] Khai báo `depends`: `['base', 'sale_management', 'purchase', 'stock', 'contacts']`.

**Task 2: Lập trình Data Models (Python)**
*   [ ] Tạo file `models/product_template.py`: Kế thừa và thêm các field `x_agri_type`, `x_storage_conditions`.
*   [ ] Tạo file `models/stock_location.py`: Kế thừa và thêm field `x_is_farm_zone`.

**Task 3: Tùy biến Giao diện (XML Views)**
*   [ ] Tạo file `views/product_views.xml`: Chèn các field mới vào form view của Product (Tab General Information), chỉ hiện khi thuộc danh mục Nông nghiệp.
*   [ ] Tạo file `views/stock_location_views.xml`: Chèn checkbox `Is Farm Zone` vào form view của Location.

**Task 4: Nạp Dữ liệu Mẫu (CSV Data / XML Records)**
*   [ ] Tạo file `data/product_category_data.xml`: Khởi tạo sẵn các Category chuẩn: Nông nghiệp, Vật tư, Giống, Thành phẩm.
*   [ ] Tạo file `data/stock_location_data.xml`: Tự động tạo cây Location mẫu (Kho Vật tư, Khu Farm Zone).

**Task 5: Phân quyền (Security)**
*   [ ] Định nghĩa file `security/ir.model.access.csv`: Đảm bảo User nhóm `Inventory/User` có quyền đọc/ghi các trường tùy biến.

---
**Kết quả mong đợi sau Sprint 1:**
Hệ thống Odoo của bạn đã mang "hình hài" của một trang trại. Bạn có thể tạo sản phẩm là "Heo Rừng Giống" hoặc "Phân Ure", phân bổ chúng vào "Kho Lạnh" hay "Kho Phân Bón", và điểu chuyển chúng ra "Lô Đất 01". Đây là nền tảng hoàn hảo để Sprint 2 bắt đầu logic tính chi phí nuôi trồng.
