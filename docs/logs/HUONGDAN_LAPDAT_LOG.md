# Hướng Dẫn Lắp Đặt LaTeX - Log Triển Khai

Mục tiêu công việc: tạo tài liệu LaTeX hướng dẫn lắp đặt phần cứng từng cặp JSN-SR04T chi tiết (2 breadboard), khớp 100% với cấu hình GPIO/ESP-NOW của nhánh `feature/espnow-waveshare-screen`.

## Các file tạo/đổi
- MỚI: `TaiLieuThamKhaoTuTao/HuongDanLapDat/HuongDanLapDat.tex` (~1280 dòng, 5 phần / 18 chương).
- MỚI: `TaiLieuThamKhaoTuTao/HuongDanLapDat/HuongDanLapDat.pdf` (42 trang, đã biên dịch).
- MỚI: `TaiLieuThamKhaoTuTao/HuongDanLapDat/images/` — 6 ảnh copy từ `TaiLieuThamKhaoTuTao/TaiLieu_PhanCung/images/` (yolo_uno_pinout, sr04t, buzzer, waveshare_lcd7, dashboard-screen-img, architecture).

## Nội dung tài liệu
- Phần I (Ch 1–4): giới thiệu, tổng quan hệ thống, BOM chính + BOM linh kiện thêm (2 breadboard), dụng cụ/an toàn.
- Phần II (Ch 5–7): sơ đồ chân Yolo:Uno, bảng GPIO thật từ `firmware/sensor-node/include/Config.h`, cấu tạo JSN-SR04T (Mode 0, nhịp R27).
- Phần III (Ch 8–12): 2 breadboard (BB1 = trước: FRONT/LR/RF; BB2 = sau: L REAR/R REAR/REAR), đấu nguồn 5V/GND, 6 cặp lắp đặt — mỗi cặp có sơ đồ TikZ (`\wireDiagram`) + bảng đấu dây (VCC/Trig/Echo/GND), còi buzzer, checklist.
- Phần IV (Ch 13–15): ESP-NOW, khởi động, kiểm tra hoạt động.
- Phần V (Ch 16–18): bảng tra cứu nhanh, xử lý sự cố, build/flash.

## Bảng cấu hình khớp nguồn sự thật
| Cặp | Trig | Echo | Breadboard |
|-----|------|------|------------|
| FRONT | GPIO5 | GPIO6 | 1 (trước) |
| LR | GPIO7 | GPIO8 | 1 |
| RF | GPIO9 | GPIO10 | 1 |
| L REAR | GPIO17 | GPIO18 | 2 (sau) |
| R REAR | GPIO21 | GPIO38 | 2 |
| REAR | GPIO3 | GPIO4 | 2 |

- `BUZZER_PIN = 11`; KHÔNG dùng GPIO 47/48 (chip PSRAM chiếm).
- ESP-NOW: channel 1; sender `80:b5:4e:e2:00:f4` (sensor-node); receiver `64:e8:33:7c:3f:e0` (waveshare); interval 500 ms; timeout 1500 ms; struct packed `float distance_cm[6] + uint8_t valid[6]`.
- Quy ước dây: đỏ = VCC, đen = GND, xanh dương = Trig, teal = Echo.
- Quy ước nhãn board Yolo:Uno (không in số GPIO, in nhãn Arduino Uno D0–D13/A0–A7): D2=GPIO5, D3=6, D4=7, D5=8, D6=9, D7=10, D8=17, D9=18, D10=21, D11=38, A2=GPIO3, A3=4, A4=11 (buzzer). Nguồn: `pins_arduino.h` (AITT-VN/ohstem_arduino_board, variant yolo_uno). Toàn bộ tài liệu ghi dạng "GPIO5 (D2)".

## Kết quả kiểm thử (build)
- Preamble sao chép từ `TaiLieu_PhanCung.tex` (pdflatex + babel vietnamese + font T5/T1, biên dịch 3 lượt):
  `~/.local/bin/pdflatex -interaction=nonstopmode -halt-on-error HuongDanLapDat.tex`
- Pass 1–3: thành công, `Output written on HuongDanLapDat.pdf (42 pages)`.
- Đã dọn lỗi LaTeX khi chuyển bảng: `\begin{tabularx}` phải khép bằng `\end{tabularx}` (bảng tab:test-quick).
- Còn 2 cảnh báo Overfull hbox rất nhỏ (4.6pt và 3.5pt, < 2 mm) tại dòng 163–164 và 334–335 — chấp nhận được, không ảnh hưởng bố cục.
- Các bảng lần lượt chuyển sang `tabularx` để hết tràn: BOM chính, BOM breadboard, 6 bảng dây, buzzer, spec JSN-SR04T (`lX`), ESP-NOW, quick-ref, test-quick, bảng chân quan trọng Ch5 (`lXX`), bảng tổng hợp Ch6 (`clllX`), quick-ref Ch16 (`ccXllll`).
- Sau khi thêm cột nhãn D/A ↔ GPIO, 3 bảng (Ch5, Ch6, Ch16) tràn 21–32pt → chuyển sang `tabularx`, compile lại sạch (còn đúng 2 overfull <5pt như trước).

## Hướng dẫn vận hành / demo
- Sửa tiếng Việt/chỉnh nội dung: `TaiLieuThamKhaoTuTao/HuongDanLapDat/HuongDanLapDat.tex`.
- Biên dịch lại (chạy trong thư mục tài liệu, 3 lượt):
  ```bash
  cd TaiLieuThamKhaoTuTao/HuongDanLapDat
  for i in 1 2 3; do ~/.local/bin/pdflatex -interaction=nonstopmode -halt-on-error HuongDanLapDat.tex; done
  ```
- Mở PDF `HuongDanLapDat.pdf`; phần nội dung đấu dây đối chiếu với `firmware/sensor-node/include/Config.h` trước khi lắp thật.
