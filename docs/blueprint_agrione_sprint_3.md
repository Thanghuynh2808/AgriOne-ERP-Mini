# Blueprint: AgriOne ERP Mini - Sprint 3
## Financial Flow: Kế toán Chi phí Lứa Nuôi & Doanh Thu Doanh Trại

### 1. Mục tiêu Sprint 3
Giống như phòng kế toán hợp nhất (DIH) của Dickson Group gom toàn bộ chi phí/doanh thu vào một "Single Source of Truth", Sprint 3 của AgriOne có nhiệm vụ: Tính được chính xác **Lãi/Lỗ (P&L)** cho riêng từng `farm.batch` (Lứa nuôi) chứ không chỉ nhìn được báo cáo tài chính tổng của doanh nghiệp. Chúng ta sẽ dùng tính năng cực mạnh của Odoo là **Analytic Account (Kế toán Quản trị)** để làm điều này.

---

### 2. Kiến trúc Data Model (Odoo ORM)

#### 2.1. Liên kết Kế toán (Analytic Account)
Mỗi một `farm.batch` ở Sprint 2 sẽ đại diện cho một Trung tâm Chi phí/Doanh thu.
*   **Model Kế thừa (`farm.batch`):**
    *   `analytic_account_id` (Many2one -> `account.analytic.account`): Mỗi lứa nuôi sẽ tự động sinh/link với 1 tài khoản kế toán phân tích.
    *   *(Computed fields):* `total_cost` (Tổng chi phí), `total_revenue` (Tổng doanh thu), `gross_margin` (Lãi gộp).

#### 2.2. Ghi nhận Thành Phẩm (Harvesting)
Khái niệm "Thu hoạch/Xuất chuồng". Đem con giống đã lớn biến thành "Thành phẩm", có số lượng và giá trị tồn kho cụ thể để bán lấy tiền.
*   **Model:** `farm.harvest` (Nằm trong `farm.batch`)
    *   `batch_id` (Many2one).
    *   `product_id` (Many2one -> Sản phẩm loại Finished Good, ví dụ: Thịt Heo Rừng).
    *   `quantity_produced` (Float): Số lượng (Kg/Con) thực tế thu hoạch.
    *   `unit_cost` (Float): Chờ xác định từ tổng chi phí chia ngược lại.

---

### 3. Quy trình Vận hành (Workflow Mapping)

#### Luồng 1: Tự động hóa Tài khoản Phân tích (Analytic Logic)
1.  **Hook (Khi tạo Batch):** Khi người dùng chuyển trạng thái `farm.batch` sang `In Progress`, code tự động tạo 1 `account.analytic.account` tên trùng với Batch (VD: `BATCH/001 - Hè Thu 2026`).
2.  **Tracking chi phí điện/nước/nhân công (Purchasing):** Khách hàng nhận hóa đơn tiền điện hoặc trả lương. Kế toán vào module *Accounting*, nhập *Vendor Bill*, và gán dòng chi phí đó vào Analytic Account `BATCH/001`. Chi phí tự động cộng dồn vào Lứa nuôi.
3.  **Tracking giá vốn vật tư tự động:** (Khai thác Stock Valuation - Giá trị tồn kho Odoo). Khi kho bị trừ trong quá trình Tiêu hao (Sprint 2), Odoo tự ghi nhận giá trị lượng cám/phân bón mất đi vào Analytic Account tương ứng (Tùy cấu hình kế toán Odoo, có thể cần viết thêm logic kết nối `stock.move` với `analytic.line`).

#### Luồng 2: Thu hoạch & Phân bổ Giá thành (Harvesting & Costing)
1.  **Nhập kho thu hoạch:** User nhấn nút "Harvest" (Thu hoạch) trên `farm.batch`. Nhập vào số lượng thu hoạch thực tế (Ví dụ: Thu được 500Kg Nông sản).
2.  **Nhập Kho Thành Phẩm:** Hệ thống sinh phiếu Nhập kho (Receipt) 500Kg thành phẩm vào khu vực kho `WH/Stock/Thanh_Pham_Cho_Ban`.
3.  **Tính giá vốn:** Lấy `Tổng chi phí của Analytic Account` / `500kg` ra `Giá sản xuất (Cost per Unit)`. Cập nhật giá này vào thẻ kho (Standard Price hoặc AVCO trong Odoo).

#### Luồng 3: Bán hàng (Sales & Revenue)
1.  **Tạo SO (Sales Order):** Lên đơn bán 500kg Nông sản cho Thương lái X. 
2.  **Xuất Hóa đơn (Invoice):** Xuất hóa đơn thu tiền. Kế toán nhớ gán Analytic Account `BATCH/001` vào dòng doanh thu trên Invoice.
3.  **Báo cáo cuối cùng:** Mở module *Analytic Accounting*, chủ trang trại xem được ngay: Lứa BATCH/001 tốn bao nhiêu tiền cám, điện, thu về bao nhiêu, lãi gộp exacly bao nhiêu %.

---

### 4. Danh sách Công việc cho Lập trình viên (Task List)

**Task 1: Cấu hình Odoo Base**
*   [ ] Bật tính năng Analytic Accounting ở Settings -> Accounting.
*   [ ] Cấu hình Valuation (Hạch toán tự động) trong Product Category.

**Task 2: Lập trình Logic Kế toán (Python)**
*   [ ] Viết override hàm `write` / `create` (hoặc method `action_start`) của `farm.batch` để tự gọi `create()` trên model `account.analytic.account`.
*   [ ] Viết model mới `farm.harvest`. Viết hàm `action_harvest`: 
        * Tạo phiếu nhập `stock.picking` để nhập Thành phẩm vào Kho dự trữ theo tổng khối lượng.
        * Tính toán chi phí dự kiến.

**Task 3: Cập nhật Giao diện (XML Views)**
*   [ ] Thêm field `analytic_account_id` (Readonly) vào form view `farm.batch`.
*   [ ] Thêm Tab mới "Thu hoạch" (Harvesting) vào form.
*   [ ] (Tùy chọn) Thêm 1 Smart Button nhỏ xinh ở góc trên bên phải của form `farm.batch` để link trực tiếp sang báo cáo P&L (Mở action xem các dòng *Analytic Lines*).

---
**Kết quả mong đợi sau Sprint 3:**
AgriOne ERP Mini đã hoàn thiện một luồng khép kín (End-to-End Workflow). Từ việc nhập vật tư, tiêu hao lên cây trồng, cho đến thu hoạch ra thành phẩm nhập kho, và chốt chi phí/doanh thu chính xác tới từng đồng cho mỗi một mùa vụ. Đây là sức mạnh cốt lõi mà Odoo mang lại, tương đương với giải pháp quản trị của các tập đoàn khổng lồ.
