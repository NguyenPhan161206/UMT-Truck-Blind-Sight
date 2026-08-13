# Waveshare Screen — Restore & 1-Sensor Demo Log

> Module: `firmware/waveshare-screen/` — Khôi phục màn hình Waveshare 7" và demo luồng dữ liệu `left_front` từ laptop.
> Ngày: 2026-08-13 | Máy: Linux (Ubuntu) — `/home/binhnguyen/Downloads/Project_XeTai`

## Mục tiêu
1. Khôi phục firmware `waveshare-screen` (ESP-IDF thuần, LVGL) lên board Waveshare ESP32-S3 Touch LCD 7 (800x480) sau khi bị flash nhầm firmware `sensor-node` làm màn hình tối.
2. Demo end-to-end với **1 cảm biến ảo `left_front`**: laptop publish telemetry → CoreIoT rule chain → shared attributes → màn hình cập nhật arc + `warning_status`/`relay`/`buzzer`.

## Bối cảnh & quyết định thiết kế
- Board duy nhất hiện có là **Waveshare 7"** (`/dev/ttyACM0`, chip ESP32-S3 QFN56, PSRAM 8MB, MAC `64:e8:33:7c:3f:e0`).
- **Không thể chạy cảm biến vật lý trên board này**: GPIO5 = LCD RGB DE (xung đột Trig pin 5 sensor-node), GPIO6 không đưa ra header; board chỉ lộ I2C(8/9), RS485(15/16), CAN(19/20), TF(11/12/13). JSN-SR04T không phải RS485/CAN.
- Demo cảm biến vật lý hoãn cho đến khi có board có GPIO trống (Yolo:Uno ~350K VND).
- Màn hình chỉ có 6 arc (`front, rear, left_front, left_rear, right_front, right_rear`), parse độc lập từng key → **gửi mỗi `left_front` là đủ để demo arc trái-trước + trạng thái cảnh báo** (rule chain JS đã xử lý trường hợp `right_front = null`).

## Các file đã tạo / chỉnh sửa
| File | Thay đổi |
|---|---|
| `config/keys.json` | TẠO (gitignored): token sensor-node `OpXQiVBnETXAgVehd2Vg` + screen `lyeFK1raLOPmjx7bEApw` |
| `tools/sim_left_front.py` | TẠO: publish `{"left_front": x}` định kỳ (sin sweep 15–180cm hoặc `--distance` cố định) |

## Hướng dẫn build / flash / demo
### Build (lần đầu tải ESP-IDF + LVGL, 30–90 phút)
```bash
cd firmware/waveshare-screen
PIP_INDEX_URL=https://pypi.org/simple ~/.venv-pio/bin/pio run -e yolo_uno
```
### Flash (udev đã cấu hình, không cần sudo)
```bash
~/.venv-pio/bin/pio run -e yolo_uno -t upload --upload-port /dev/ttyACM0
```
### Monitor (xác nhận LCD + WiFi HCMUT-MEETING + MQTT OK)
```bash
~/.venv-pio/bin/pio device monitor -p /dev/ttyACM0 -b 115200
```
### Demo 1 cảm biến (laptop đóng vai sensor-node)
```bash
~/.venv-pio/bin/python3 -u tools/sim_left_front.py --interval 1        # quét 15–180cm
~/.venv-pio/bin/python3 -u tools/sim_left_front.py --distance 35        # giá trị cố định
```
> Nếu muốn gây DANGER (<20cm): `--distance 15` → màn hình hiện cảnh báo đỏ, relay ON.

## Kết quả thực hiện
- [x] Cài `paho-mqtt` vào `~/.venv-pio` (v2.1.0).
- [x] Tạo `config/keys.json`, test kết nối MQTT publish thành công (rc=0, `{"left_front":35.0}`).
- [x] Build waveshare-screen — **SUCCESS 467s** (lần đầu tải ESP-IDF `framework-espidf@4.60001.0`, toolchain-riscv32-esp & xtensa-esp-elf 15.2.0, LVGL 9.1 + esp_lvgl_adapter/GT911/mqtt/cjson qua `src/idf_component.yml`). Firmware `.pio/build/yolo_uno/firmware.bin` 1288992 bytes.
- [x] Flash lên board (23s, hash verified) — board hiện trên `/dev/ttyACM0`/`ttyACM1` (re-enumerate sau reset).
- [x] Verify màn hình: **LCD sáng, dashboard LVGL hiển thị** (xác nhận bởi user).
- [x] WiFi: đổi SSID tạm sang hotspot `Ngôn luyền` (`coreiot_client.h`) → **Connected, IP `10.215.18.26`** (SSID gốc `HCMUT-MEETING` chỉ có ở trường).
- [x] MQTT Connected `app.coreiot.io:1883`; nhận shared attributes liên tục từ rule chain.
- [x] Demo `left_front`: `15cm` → **`vehicle_detected=true, warning_status=DANGER, relay=ON, buzzer=ON`**; `49cm` → `WARNING`; `>50cm` → `NORMAL` (log `/tmp/opencode/screen_danger.log`).

## Vấn đề đã gặp & xử lý
1. **Hết dung lượng đĩa** trong build lần đầu (98%): `rm -rf ~/.cache/google-chrome ~/.cache/BraveSoftware ~/.cache/vscode-cpptools ~/.cache/kagglehub ~/zoom_amd64.deb` + `pip cache purge` + xóa `~/.platformio/.cache/downloads/*` cũ + package `toolchain-riscv32-esp` gãy (`No space left on device` / `.piopm` broken) → build lại sạch.
2. **WiFi không kết nối (Reason 201 NO_AP_FOUND)**: SSID `HCMUT-MEETING` không có ở quán cà phê; đổi sang hotspot `Ngôn luyền` (chú ý phân biệt hoa/thường — nmcli hiển thị `Ngôn luyền` với chữ "l" thường).
3. **Monitor terminal lỗi non-TTY** (`pio device monitor` fail) → dùng pyserial inline để bắt log.
4. **Port re-enumerate** sau mỗi flash (ttyACM0↔ttyACM1) → luôn kiểm tra `ls /dev/ttyACM*` trước khi đọc log.
5. **Màn hình "đứng hình" giữ giá trị cuối (15cm DANGER)** sau khi sim dừng — firmware cũ không có cơ chế stale: `is_stale` chỉ set `true` lúc init, không bao giờ quay lại sau khi có data; `coreiot_client_has_recent_data()` đã viết nhưng không được gọi. Đã fix (xem mục Stale Data Fix bên dưới).

## Stale Data Fix (chống DANGER ảo khi mất dữ liệu)
- **Vấn đề**: khi nguồn telemetry (sim/cảm biến) dừng, màn hình giữ nguyên giá trị + trạng thái DANGER cuối cùng, gây hiểu lầm nguy hiểm.
- **Thay đổi**:
  - `sensor_model.{h,c}`: thêm `sensor_model_mark_all_stale()` — đánh dấu cả 6 cảm biến `is_stale = true`.
  - `ui_dashboard.c`: thêm timer `s_stale_check_timer` (mỗi 1s) gọi `coreiot_client_has_recent_data(2000)`; nếu không có MQTT data trong 2000ms → `mark_all_stale()` + hiển thị `-- cm NO DATA` (màu xám), arc ngừng blink, `RELAY: -- | NO DATA`, `BUZZER: --`, `OVERALL: NO DATA`. `evaluate_hazard()` bỏ qua sensor stale.
  - `sensor-node/include/CoreiotConfig.h`: `COREIOT_PUBLISH_INTERVAL_MS` 500 → **250ms** (realtime hơn; hiệu lực khi flash sensor-node).
- **Kết quả**: kill sim ~5s → màn hình hiển thị NO DATA (user xác nhận); chạy lại sim → dữ liệu cập nhật realtime bình thường.
- **Độ trễ hiện tại**: sensor-node/sim publish 250–500ms + RTT cloud ~112ms → tổng ~200–500ms/lần cập nhật.

## Vận hành sau này
- Có Yolo:Uno → build `sensor-node` (`firmware.bin` sẵn trong `firmware/sensor-node/.pio/build/yolo_uno/`), flash vào board mới, demo cảm biến vật lý + màn hình cùng lúc trên 2 board.
- Về trường HCMUT: đổi lại `COREIOT_WIFI_SSID` trong `coreiot_client.h` về `HCMUT-MEETING` / `hcmut@meeting` rồi build+flash (hoặc giữ nguyên hotspot nếu muốn).
