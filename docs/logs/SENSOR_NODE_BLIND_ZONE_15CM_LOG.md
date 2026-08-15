# Sensor Node - Hạ vùng mù đo lường 25cm → 15cm & Chẩn đoán S1/S5

Target Module: `sensor-node/` (sender) + `waveshare-screen/` (receiver)
Microcontroller: ESP32-S3 (Yolo:Uno, Embedded PSRAM 8MB)
Board: `yolo_uno` (PlatformIO, Arduino framework)
Serial Port sensor-node: `/dev/ttyACM1` (native USB CDC, MAC `EC:DA:3B:51:77:94`)
Nhánh: `feature/espnow-waveshare-screen`

---

## 🎯 Vấn đề

Trong demo thực tế, các cảm biến đo được vật ở ~20–24 cm nhưng màn hình luôn hiển thị `-- cm` dù đèn cảm biến vẫn chớp đều. Người dùng quan sát "S2, S3 bị liệt" và hỏi kiểm tra lại ánh xạ slot trên màn hình so với tài liệu.

## 🔍 Chẩn đoán

### 1. Đọc log serial trực tiếp (18s)

Bắt log REJECT qua cổng USB-JTAG (non-blocking + `select`, không kích DTR để tránh re-enumerate):

```text
[S2] REJECT: Khoang cach duoi vung do 25 cm | Pulse: 1275 us | Raw: 21.87 cm
[S3] REJECT: Khoang cach duoi vung do 25 cm | Pulse: 1322-1409 us | Raw: 22.67-24.16 cm
```

- S2/S3 **nhận echo ổn định** nhưng mọi giá trị ~21–24 cm nằm **dưới `MIN_DISTANCE_CM = 25`** (vùng mù theo datasheet JSN-SR04T) → bộ lọc loại hết → hiển thị `--`.
- **S1 (LR, GPIO7/8)**: `timeout, Pulse 0` → dây Echo GPIO8 không thông.
- **S5 (REAR, GPIO3/4)**: `Echo bi giu HIGH truoc khi Trigger` → dây Echo GPIO4 bị kẹt cao (chạm rail/nguồn).

### 2. Phát hiện xung đột quy ước đặt tên slot (gốc rễ nhầm lẫn)

- **Màn hình** (`ui_dashboard.c:88-89`): nhãn **S1–S6** theo thứ tự slot ESP-NOW (`sensor_id_t`): `S1=Front, S2=Rear, S3=L-Front, S4=L-Rear, S5=R-Front, S6=R-Rear`.
- **Log serial / Config.h**: chỉ số **S0–S5** theo thứ tự vật lý: `S0=FRONT, S1=LR, S2=RF, S3=L REAR, S4=R REAR, S5=REAR`.

Bảng quy đổi đầy đủ (đã xác minh khớp code, tài liệu và board thật):

| Màn hình | Tên | GPIO (Trig/Echo) | Log serial | Trạng thái |
|---|---|---|---|---|
| S1 (Front) | FRONT | 5 / 6 | S0 | Khỏe |
| S2 (Rear) | REAR | 3 / 4 | S5 | LỖI: echo kẹt HIGH |
| S3 (L-Front) | LR | 7 / 8 | S1 | LỖI: echo timeout |
| S4 (L-Rear) | L REAR | 17 / 18 | S3 | Đo được ~23cm (vùng mù) |
| S5 (R-Front) | RF | 9 / 10 | S2 | Đo được ~22cm (vùng mù) |
| S6 (R-Rear) | R REAR | 21 / 38 | S4 | Đo được |

→ **Vị trí màn hình KHỚP tài liệu**; "S2/S3 liệt" mà người dùng thấy chính là **REAR** (GPIO4 kẹt HIGH) và **LR** (GPIO8 không thông) — 2 lỗi dây thật, không phải lỗi ánh xạ.

## 🛠️ Xử lý

### Phần mềm (đã thực hiện)

`firmware/sensor-node/include/Config.h`:

```diff
- static const float MIN_DISTANCE_CM = 25.0f;
+ static const float MIN_DISTANCE_CM = 15.0f;
```

Build + flash:

```text
pio run -e yolo_uno                                    -> SUCCESS (RAM 14.0%, Flash 21.2%)
pio run -e yolo_uno -t upload --upload-port /dev/ttyACM1 -> SUCCESS (707424 bytes, hash verified)
```

### Phần cứng (còn lại — người dùng)

1. **S1 (LR)** → LCD "S3 (L-Front)": đấm lại / thay dây Echo teal (rãnh tín hiệu bb1 → **GPIO8 / D5**).
2. **S5 (REAR)** → LCD "S2 (Rear)": tách dây Echo teal (bb2 → **GPIO4 / A3**) ra khỏi rail `+`, thay dây mới.

## ✅ Kết quả kiểm thử (serial 18s sau khi reflash, ngưỡng 15cm)

```text
S0: 0 rejects   (FRONT — OK)
S1: 174 rejects (LR — vẫn lỗi: "vuot 450 cm", raw ~1637 cm, dây Echo chưa thông)
S2: 3 rejects   (RF — gần hoàn chỉnh, chỉ lệch mép 500cm)
S3: 0 rejects   (L REAR — HẾT LỖI, ~23cm giờ hợp lệ)
S4: 0 rejects   (R REAR — HẾT LỖI)
S5: 181 rejects (REAR — vẫn lỗi: "Echo bi giu HIGH", dây Echo chạm rail)
```

## 📌 Kết luận

- Hạ vùng mù 25→15 cm **đã cứu LCD "S4" (L REAR), "S5" (R-Front/RF) và "S6" (R-Rear)** — chúng hiện số thay vì `--`.
- Hai ô còn lại trên màn hình chưa có số: **"S2 (Rear)"** và **"S3 (L-Front)"** — do lỗi dây Echo phần cứng, cần người dùng sửa như mục "Phần cứng".
- Quy ước đặt tên S1–S6 (màn hình) ≠ S0–S5 (log serial) cần được lưu ý trong các phiên debug sau.

## 🗂️ File đã chỉnh sửa

- `firmware/sensor-node/include/Config.h` — hạ `MIN_DISTANCE_CM` 25 → 15.
- (Mới) `docs/logs/SENSOR_NODE_BLIND_ZONE_15CM_LOG.md` — log này.
