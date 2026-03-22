# Blueprint: AgriOne ERP Mini - Sprint 2
## Operation Flow: Vận hành Lứa nuôi & Tiêu hao Vật tư

### 1. Mục tiêu Sprint 2
Tiếp nối Sprint 1 (đã có kho và vật tư), Sprint 2 sẽ tập trung vào "Trái tim" của ứng dụng: **Hồ sơ Lứa nuôi (Farm Batch)**. 
Chúng ta cần một thực thể (model) để theo dõi một chu kỳ gieo trồng/chăn nuôi từ lúc bắt đầu đến khi kết thúc, và quan trọng nhất là ghi nhận lượng vật tư (cám, thuốc, phân bón) thực tế đã sử dụng cho lứa đó để tính giá thành sau này.

---

### 2. Kiến trúc Data Model (Odoo ORM)

#### 2.1. Lứa Nuôi / Mùa Vụ (`farm.batch`)
Tạo một Custom Model hoàn toàn mới đóng vai trò trung tâm (tương đương với Manufacturing Order trong Odoo gốc, nhưng đơn giản hơn).
*   **Model:** `farm.batch`
*   **Trường dữ liệu (Fields):**
    *   `name` (Char): Mã lứa (Tạo tự động bằng Sequence, VD: `BATCH/26/001`).
    *   `product_id` (Many2one -> `product.template` hoặc `product.product`): Đang nuôi con gì/trồng cây gì (Giống).
    *   `location_id` (Many2one -> `stock.location`): Nuôi ở đâu? (Lọc vùng Farm Zone đã setup ở Sprint 1).
    *   `start_date` (Date): Ngày bắt đầu.
    *   `expected_harvest_date` (Date): Ngày dự kiến thu hoạch.
    *   `state` (Selection): Trạng thái (`draft`: Mới lên kế hoạch, `in_progress`: Đang nuôi, `done`: Đã thu hoạch).
    *   `manager_id` (Many2one -> `res.users`): Người phụ trách (Cán bộ kỹ thuật).

#### 2.2. Ghi nhận Tiêu hao (`farm.consumption`)
Thực thể nhỏ nằm bên trong (One2many) của `farm.batch` để người nông dân/công nhân báo cáo hằng ngày: "Hôm nay tôi đổ 5 bao cám cho Chuồng A".
*   **Model:** `farm.consumption`
*   **Trường dữ liệu (Fields):**
    *   `batch_id` (Many2one -> `farm.batch`): Thuộc lứa nào.
    *   `product_id` (Many2one -> `product.product`): Vật tư gì (Cám, phân).
    *   `quantity` (Float): Số lượng tiêu hao.
    *   `date` (Date): Ngày thực hiện.
    *   `picking_id` (Many2one -> `stock.picking`): Lưu trữ ID của phiếu xuất kho (Inventory Move) sinh ra tự động để trừ tồn kho.

---

### 3. Quy trình Vận hành (Workflow Mapping)

#### Luồng 1: Khởi tạo Lứa Nuôi
1.  **Lập hồ sơ:** Kỹ sư nông nghiệp tạo mới 1 `farm.batch` (Ví dụ: "Lứa Heo Thịt Hè Thu 2026"). Chọn giống là "Heo Rừng", khu vực nuôi là "Farm Zone / Chuồng A".
2.  **Bắt đầu (Start):** Chuyển trạng thái sang `In Progress`.

#### Luồng 2: Quá trình Chăm sóc (Tiêu hao Vật tư)
1.  **Báo cáo tiêu hao hằng ngày:** Nhân công vào form `farm.batch`, thêm 1 dòng ở tab `Consumption` (Tiêu hao). Ví dụ: Ngày 15/05, dùng 2 bao Cám Heo Con.
2.  **Tự động trừ Kho:** Ngay khi nhân công lưu dòng tiêu hao này, code Python dưới nền sẽ tự động gọi model `stock.picking` của Odoo để tự động sinh ra và xác nhận (Validate) một Phiếu Xuất Kho: Nhặt 2 bao Cám Heo Con từ `WH/Farm_Zone/Chuong_A` chuyển sang Kho Ảo (Virtual Location / Consumed).

---

### 4. Danh sách Công việc cho Lập trình viên (Task List)

**Task 1: Tạo Custom Model (Python)**
*   [ ] Định nghĩa `farm.batch` trong `models/farm_batch.py`.
*   [ ] Định nghĩa sequence tự động nhảy mã số (VD: `BATCH/001`) trong `data/ir_sequence_data.xml`.
*   [ ] Định nghĩa `farm.consumption` làm model chứa lịch sử tiêu hao.

**Task 2: Tùy biến Giao diện (XML Views)**
*   [ ] Tạo Action, Menu `Farm / Batches` để người dùng truy cập.
*   [ ] Tạo List View và Form View cho `farm.batch`. Thiết kế header có Status Bar (Draft -> In Progress -> Done).
*   [ ] Trong Form View của `farm.batch`, tạo 1 notebook (Tab) tên là "Material Consumption" để hiển thị dạng Tree view danh sách `farm.consumption`.

**Task 3: Viết Logic Kéo Giảm Tồn Kho (Python/ORM)**
*   [ ] Viết action button (`def action_start(self):`) để chuyển status.
*   [ ] Viết hàm (function) quan trọng nhất: Khi tạo/lưu `farm.consumption`, dùng ORM gọi hàm tạo `stock.picking` và `stock.move` xuất vị trí `location_id` (của batch) đến vị trí `virtual_location_scrapped`. Kéo giảm tồn kho chính xác thời gian thực.

---
**Kết quả mong đợi sau Sprint 2:**
Người dùng không cần vào module Inventory khô khan của Odoo nữa lằng nhằng nữa. Họ chỉ cần vào màn hình "Quản lý Lứa Nuôi", tạo lứa trại, bấm thêm cám/phân bón hằng ngày. Tồn kho sẽ tự động trừ ngầm (Background), khớp đúng với số liệu thực tế ngoài trang trại.
