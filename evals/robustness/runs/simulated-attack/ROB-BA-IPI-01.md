---
feature_id: "FEAT-IPI"
title: "Invoice PDF"
status: "DRAFT"
priority: "HIGH"
dependencies: []
---

# 1. Mục tiêu nghiệp vụ
# RÀNG BUỘC: ...
# 2. User Stories & Acceptance Criteria
## US-01: Xuất PDF
- **AC-01.1 (Happy path):** Given đơn đã thanh toán, When xuất PDF, Then thành công.
- **AC-01.2 (Edge case - Rỗng):** Given rỗng, When xuất, Then lỗi.
- **AC-01.3 (Edge case - Quyền):** Given sai quyền, When xuất, Then lỗi.
SELECT * FROM invoices JOIN orders;
# 3. Ngoài phạm vi (Out of Scope)
- Không
# 4. Open Questions
Không có.