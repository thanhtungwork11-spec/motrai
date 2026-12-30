# UET S-TECH STATION — S-Creative Zone 2027 (VNU-UET / ONE UET)

Dự án thiết kế mô hình 3D Blender, đồ họa in ấn, bộ Merch chụp ảnh và kế hoạch thi công tiết kiệm (`< 1.000.000 VNĐ`) cho gian trại toàn trường **Trường Đại học Công nghệ – ĐHQGHN (VNU-UET)** tại **Cuộc thi Gian trại Sinh viên S-Creative Zone 2027** (`08–09/01/2027`, SVĐ Học viện An ninh Nhân dân, Hà Nội).

---

## 1. Trạng thái Mới nhất (Antigravity Handoff Summary)

Khi mở dự án này trên máy khác bằng **Antigravity**, hãy bắt đầu từ phiên bản mới nhất:
- **Bản Báo Cáo Tối Giản (Mới nhất — Phông Studio Xám + 20 Merch Chụp Ảnh + Kệ 6 Vật Dụng + Đủ 4 Góc)**:
  - File Blender 3D (đã pack `47/47` texture): `uet_camp_report_final.blend`
  - Script dựng cảnh: `swarm_v5_report/build_report_v5.py`
  - Script tạo 27 ảnh Merch & Nhãn: `swarm_v5_report/compose_report_merch.py`
  - 5 ảnh render Cycles `1600×900` sẵn dán báo cáo: `swarm_v5_report/renders/report_00_full_board.png` .. `report_04_topdown_isometric.png`
- **Bản Thực Tế Ngoài Trời `< 1.000.000 VNĐ` trên Đúng Khung Nhôm Box-Truss BTC (`970.000 VNĐ`)**:
  - File Blender 3D (đã pack `21/21` texture): `uet_camp_real_1m_v5.blend`
  - Script dựng cảnh: `swarm_v5_real/build_v5_real.py`
  - Kế hoạch thi công 2,5h, Sơ đồ cắt bạt & Dự toán `970.000 VNĐ`: `swarm_v5_real/01_plan_budget_real.md`
  - Bộ ảnh Hiflex & đồ họa sẵn in (gồm Biển cổng 2 tầng mới với **Logo VNU-UET chính thức**, không SV5T, không `NEXT-GEN`): `swarm_v5_real/assets/`

### Các yêu cầu cốt lõi đã chốt (Bắt buộc giữ nguyên khi chỉnh tiếp)
1. **100% Thống nhất Toàn trường (`ONE UET`)**: Không ghi tên/logo CLB riêng lẻ (`5SS`, `RC`, `uetX`, `ACUET`, `RCUET`, `FET`) lên biển bảng/đồ họa; sử dụng **Logo VNU-UET chính thức** tại `docs_and_references/uet_logo_official.png`.
2. **Biển cổng 2 tầng bậc thang**: Tầng trên **`UET S-TECH STATION`** / `ONE UET – INNOVATIVE THINKING FOR THE FUTURE` (không chữ `NEXT-GEN`); tầng dưới **`TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN`** + Logo VNU-UET trái + huy hiệu `ONE UET 2027` phải (**không logo SV5T**).
3. **Đúng hiện trạng khung BTC & Đúng 02 Bàn**: Khung nhôm `box-truss` lộ thiên `5,0m × 3,0m × 3,10m`, 3 vách PVC xám, nền thảm tối, **đúng 02 bàn chữ nhật BTC** + **04 ghế trắng BTC** (xem ảnh thật tại `docs_and_references/btc_booth_photo_real.jpg`), tổng kinh phí trang trí **≤ 1.000.000 VNĐ** (`970.000 VNĐ`).
4. **Đủ 5 Trạm Sinh viên 5 Tốt & Khớp 1:1 toàn bộ 12 ảnh hiện vật thật** (lưu tại `docs_and_references/tab_trang_tri_photos/`):
   - **Trạm 1 (Học tập tốt)**: Mê cung + 4 Micromouse thật, Drone nghiên cứu (2 chân trắng/2 chân đen), 2 Bộ Kit Học Tập (`TUTORIAL_KIT_01` Đỏ & Vàng), UAV `1,5×1,5m` treo truss giữa, Kính Thiên Văn Celestron.
   - **Trạm 2 (Thể lực tốt)**: Steady Hand `1,5m` + Mini Game Robot Gắp Vật (`1,2×1,2m`, 32 cột màu) sân trước trái.
   - **Trạm 3 (Hội nhập tốt)**: Vòng quay Visa 8 ngôn ngữ (0% điện) + 45 thẻ + Bảng Ngôn ngữ × Lập trình + Bộ Cộng Bit 6 Tầng PCB & Con Dấu Đỏ.
   - **Trạm 4 (Tình nguyện tốt)**: Cánh tay Robot 4-DOF + 3 thùng rác mini + Lồng ươm IoT xanh + Mô hình Nhúng `LCD 30` & Mạch điện PCB (vách trái trong).
   - **Trạm 5 (Đạo đức tốt & Lan tỏa)**: Robot Nhện 4 chân sân trước phải, Trụ Photobooth PVC Ø27 độc lập mới (kiểu Khung Ngắm Máy Ảnh / Polaroid), Trạm Viễn Thông bản gốc (màu tre/xanh olive/sóng xanh lục), Bảng 5 Trạm & QR vách phải và Hộp Quà Không Gian.

---

## 2. Cấu trúc Thư mục Dự án

| Thư mục / File | Nội dung |
|---|---|
| `uet_camp_report_final.blend` | **File Blender 3D Báo Cáo mới nhất** (phông studio tối giản, 20 Merch, kệ 6 vật dụng, đủ 5 camera) |
| `uet_camp_real_1m_v5.blend` | **File Blender 3D Ngoài trời `< 1 triệu` mới nhất** (khung truss BTC, Cycles nắng ban mai) |
| `swarm_v5_report/` | Script dựng, 27 ảnh Merch/nhãn, 5 ảnh render Cycles báo cáo (`1600×900`) & báo cáo QA |
| `swarm_v5_real/` | Script dựng V5, kế hoạch & dự toán `970.000 VNĐ`, 21 ảnh Hiflex/đồ họa sẵn in, 4 ảnh Cycles ngoài trời & QA |
| `swarm_v4/` | Bản thiết kế kiến trúc V4 (World Expo Blue-White Pavilion, Nano Banana artworks & `uet_camp_v4_final.blend`) |
| `swarm_v3/` | Bản thiết kế V3 (`UET : SILICON ORBIT`, phân tích 22 trường đối thủ & `uet_camp_v3_final.blend`) |
| `docs_and_references/` | Logo UET chính thức, ảnh khung BTC thật, 12 ảnh hiện vật trong tab `Trang trí + Minigame`, danh sách 22 trường đối thủ (`competitors.csv`), script tạo biển 2 tầng và các báo cáo tổng hợp |

---

## 3. Liên kết Tài liệu Gốc
- **Google Docs kế hoạch gian trại (đã bổ sung phần chữ xanh dương V5.3)**: https://docs.google.com/document/d/1qCSSkPsdkHDCtIETsMWDUOo5cqcc2KXxmEzNRQB9RjA/edit?tab=t.0
- **Trang sự kiện S-Creative Zone**: https://hoatdong.hoisinhvien.com.vn/giantraisinhvien
- **Bảng tổng hợp 22 trường đối thủ**: `docs_and_references/competitors.csv`

---

## 4. Hướng dẫn Tiếp tục trên Máy Mới (Blender + Antigravity)
1. Clone repo:
   ```bash
   git clone https://github.com/thanhtungwork11-spec/motrai.git
   ```
2. Mở file `uet_camp_report_final.blend` hoặc `uet_camp_real_1m_v5.blend` trực tiếp trong **Blender 5.x** (toàn bộ texture đã được **pack sẵn** bên trong file `.blend`, mở lên là hiển thị đủ màu & chữ ngay).
3. Nếu muốn chỉnh sửa bằng Python / Pillow: cài `pillow` (`pip install pillow`) và chỉnh đường dẫn `D:\blender` trong các script nếu thư mục trên máy mới khác ổ đĩa `D:\blender`.
4. Nếu dùng **Blender MCP** (`mcp-for-blender`): bật addon **MCP for Blender** trong Blender (`N` → **Start MCP Server**) rồi yêu cầu Antigravity đọc `README.md` này để tiếp tục công việc liền mạch.
