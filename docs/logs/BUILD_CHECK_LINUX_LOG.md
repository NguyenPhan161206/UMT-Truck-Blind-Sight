# Build Check trên Linux - Log Kiểm Tra

Mục tiêu: cài PlatformIO trên máy Linux phát triển và biên dịch kiểm tra cả 2 firmware (sensor-node + waveshare-screen) trên environment `yolo_uno`.

## Môi trường
- OS: Linux, Python 3.12.3 (pip 26.1.2).
- PEP 668 (externally-managed) chặn pip cài vào hệ thống → tạo venv riêng:
  `python3 -m venv ~/.venv-platformio` rồi `~/.venv-platformio/bin/pip install platformio`.
- PlatformIO Core: **6.1.19** (dùng binary `~/.venv-platformio/bin/pio`).
- Board định nghĩa: `firmware/<proj>/boards/yolo_uno.json` (PlatformIO tự nhận từ thư mục local `boards/`).
- Thiết bị USB hiện diện: `/dev/ttyACM0` = ESP32-S3 `Espressif USB JTAG/serial debug unit`, serial `64:E8:33:7C:3F:E0` (MAC ESP-NOW **receiver** = waveshare-screen).

## Các file thay đổi
- KHÔNG đổi mã nguồn firmware nào. Chỉ cài công cụ + build.
- MỚI (nằm ngoài repo, không track): `~/.venv-platformio/`, `~/.platformio/`.

## Kết quả kiểm thử (build)
### 1. sensor-node (`firmware/sensor-node`, framework = arduino)
```bash
cd firmware/sensor-node
~/.venv-platformio/bin/pio run -e yolo_uno
```
- **SUCCESS** — Took 7.22 s (sau khi tải espressif32 + Arduino ESP32 core lần đầu).
- RAM: 14.0% (45752 / 327680 bytes) | Flash: 21.2% (707057 / 3342336 bytes).
- esptool tạo `firmware.bin` thành công (esp32s3 image).

### 2. waveshare-screen (`firmware/waveshare-screen`, framework = espidf)
```bash
cd firmware/waveshare-screen
~/.venv-platformio/bin/pio run -e yolo_uno
```
- **SUCCESS** — Took 92.83 s. ESP-IDF 6.0.1 (framework-espidf 4.60001.0), components: coreiot_client, sensor_model, ui_dashboard, LVGL (idf_component.yml).
- RAM: 12.3% (40364 / 327680 bytes) | Flash: 28.0% (1154109 / 4128768 bytes).

## Lỗi / cảnh báo
- Không có lỗi biên dịch nào.
- Lưu ý: chưa flash firmware; board đang nối là waveshare-screen nên **không thể flash sensor-node** cho đến khi nối board Yolo.

## Hướng dẫn vận hành
- Build lại: chạy `~/.venv-platformio/bin/pio run -e yolo_uno` trong từng thư mục firmware.
- Flash sensor-node: `.../pio run -e yolo_uno -t upload --upload-port /dev/ttyACM0` (khi nối board Yolo).
- Flash waveshare-screen: `.../pio run -e yolo_uno -t upload --upload-port /dev/ttyACM0` (board hiện tại).
- Monitor: `.../pio device monitor -p /dev/ttyACM0 -b 115200`.
