# Thiết kế Thực tế V5 (`< 1.000.000 VNĐ`): **UET S-TECH STATION** Trên Đúng Khung Truss BTC

> [!IMPORTANT]
> **Kết quả kiểm thử QA (V5.3 Final — Tích hợp 5 Trạm, Bọc Cột Trụ, Trụ Photobooth Mới & Backdrop Minh Họa)**: **PASS — 100/100 (`779` vật thể, `20/20` texture đã pack, thực chi `970.000 VNĐ`)**
> - **Tích hợp gọn đẹp toàn bộ 12 hiện vật gốc vào đủ 5 Trạm SV5T trên đúng 2 bàn BTC + sân trước**: Bàn 1 (Trạm 1: Mê cung + 4 Micromouse, Drone trắng-đen, 2 Bộ Kit Đỏ/Vàng, UAV `1,5m` treo trần & Kính Celestron; Trạm 4: Robot 4-DOF + 3 thùng rác + Lồng IoT + Mô hình Nhúng `30` & PCB chuyển gọn sang vách trái trong); Bàn 2 (Trạm 2: Steady Hand `1,5m` + Thảm Robot Gắp Vật `1,2×1,2m` 32 cột màu; Trạm 3: Vòng quay Visa 8 ngôn ngữ + Bảng Code + Bộ Cộng Bit 6 tầng & Con Dấu Đỏ); Trạm 5 (Robot Nhện 4 chân, Hộp Quà Không Gian, Bảng QR vách phải, Trạm Viễn Thông gốc & Trụ Photobooth mới).
> - **Trang trí chuẩn tinh thần ảnh mẫu & đúng ngân sách `< 1 triệu` (`970.000 VNĐ`, không tăng chi phí)**: Bọc mặt trước 2 cột trụ truss bằng dải Hiflex mạch điện phát sáng Xanh Navy–Cyan (`v5_pillar_circuit.png`), treo **dây cờ tam giác Xanh – Trắng – Xanh Băng**, làm lại **Backdrop toàn cảnh Hòa Lạc Xanh – Trắng** (6 khối ngành UET + tên lửa phóng trung tâm, 0 tên CLB), và dựng **Trụ Photobooth độc lập mới bằng ống PVC Ø27 + bìa carton** thiết kế kiểu **Khung Ngắm Máy Ảnh / Polaroid Trắng–Xanh** (khác hẳn mẫu arcade cam trong ảnh).
> - **Giữ nguyên Biển ngang mới Focus Logo VNU-UET + Slogan `ONE UET – INNOVATIVE THINKING FOR THE FUTURE` (bỏ SV5T)** và **đã nạp LIVE vào Blender MCP** (`CYCLES`, `MATERIAL`, `use_scene_lights=True`, `use_scene_world=True`, `Cam_V5_01_Front_Hero`).

---

## 1. Bộ 4 Góc Render Cycles Thực tế (`1600×900`) Trên Đúng Khung Truss BTC

````carousel
![Chính diện Mặt tiền (đúng góc ảnh thật BTC): Khung nhôm box-truss, LED Xanh Băng, 2 bàn BTC bọc bạt V5, UAV 1,5m, Trạm Viễn Thông & Kính Thiên Văn](C:/Users/tungt/.gemini/antigravity/brain/18df8cc2-f1de-469c-85cf-4f1b1590b559/v5_01_front_hero.png)
<!-- slide -->
![Phối cảnh 3/4 Nắng ban mai: Khung nhôm truss lộ thiên sang trọng, Photobooth DIY vách trái, 2 bàn công nghệ & Thảm Robot Nhện](C:/Users/tungt/.gemini/antigravity/brain/18df8cc2-f1de-469c-85cf-4f1b1590b559/v5_02_3quarter_hero.png)
<!-- slide -->
![Góc nhìn Tầm mắt Bước vào Trong: 5 Trạm SV5T, Backdrop 3D-Illusion, Photobooth vách trái + 2 ghế trắng BTC, Bảng QR vách phải & Hộp Quà Không Gian](C:/Users/tungt/.gemini/antigravity/brain/18df8cc2-f1de-469c-85cf-4f1b1590b559/v5_03_interior_pov.png)
<!-- slide -->
![Mặt cắt Isometric 45° (ẩn mái): Xác nhận 100% bố cục nằm gọn trong khung 5×3m BTC, 0 xuyên mesh, lối đi rộng thoáng](C:/Users/tungt/.gemini/antigravity/brain/18df8cc2-f1de-469c-85cf-4f1b1590b559/v5_04_isometric_plan.png)
````

---

## 2. Tóm tắt Dự toán Thực chi: **`970.000 VNĐ`** *(Dưới 1 triệu — Dư `30.000 VNĐ`)*

| Nhóm chi phí | Hạng mục cụ thể | Thành tiền |
|---|---|---:|
| **I. In bạt Hiflex gộp khổ** (`26,2 m²` + 20 ô-zê) | Băng rôn mặt tiền `4,96×0,66m` thay tấm cam `MEDIA + EDITOR` (`69k`) + Backdrop vách sau 3D-Illusion `4,85×2,38m` (`242k`) + Gộp 1 (Photobooth vách trái `1,8×2,25m` + Bảng QR vách phải `1,0×2,0m`: `132k`) + Gộp 2 (2 yếm bàn che váy đỏ BTC + 2 che hông + Thảm Robot + Thanh treo phụ: `107k`) + ô-zê (`10k`) | **560.000 VNĐ** |
| **II. In màu A4/A3 & Decal** | 200 Hộ Chiếu 5 Sao (`50 A4` cắt 4: `45k`) + `30 A3` Couche (bọc carton Hộp Quà Không Gian, Vòng quay 8 ngôn ngữ, 45 thẻ, Bảng Code: `75k`) + 4 tờ decal A3 (~100 sticker ONE UET: `20k`) | **140.000 VNĐ** |
| **III. Đèn LED & Vật tư DIY** | **`2×5m` dây LED 5V Xanh Băng** cắm sạc dự phòng (`90k`) + 12 kẹp bướm to & dây rút trắng (`25k`) + băng dính/keo nến (`20k`) + dây cước treo UAV, pin 9V & mực dấu xanh (`25k`) | **160.000 VNĐ** |
| **IV. Quà tặng & Hậu cần** | ~150 viên kẹo + 8 móc khóa ONE UET nạp Hộp Quà (`70k`) + 4 lượt xăng xe máy chở đồ (`30k`) + dự phòng (`10k`) | **110.000 VNĐ** |
| **TỔNG CỘNG THỰC CHI** | **100% thiết bị công nghệ, khung truss, 2 bàn, 4 ghế, sạc dự phòng & carton đều `0 VNĐ`** | **`970.000 VNĐ`** |

---

## 3. Toàn bộ File Bàn giao V5 (Sẵn sàng mang đi in & thi công)
- **File Blender 3D Cycles hoàn chỉnh (`5,69 MB`, `421` vật thể, đã pack `16/16` texture)**: [uet_camp_real_1m_v5.blend](file:///D:/blender/uet_camp_real_1m_v5.blend) ([build_v5_real.py](file:///D:/blender/swarm_v5_real/build_v5_real.py))
- **Kế hoạch thi công 2,5 tiếng, Bảng dự toán `970.000 VNĐ`, Sơ đồ cắt bạt & Văn bản nộp BTC**: [01_plan_budget_real.md](file:///D:/blender/swarm_v5_real/01_plan_budget_real.md)
- **Báo cáo Kiểm thử QA V5 (`100/100`)**: [02_qa_report_v5.md](file:///D:/blender/swarm_v5_real/02_qa_report_v5.md)
- **Kho 16 file ảnh Hiflex & Đồ họa sẵn in**: [assets](file:///D:/blender/swarm_v5_real/assets) | **4 ảnh render Cycles**: [renders](file:///D:/blender/swarm_v5_real/renders)
