import argparse
import json
import os
import sys
import time
import math

try:
    import paho.mqtt.client as mqtt
except ImportError:
    sys.exit("[ERROR] paho-mqtt chưa cài. Chạy: ~/.venv-pio/bin/pip install paho-mqtt")

DEFAULT_BROKER = "app.coreiot.io"
DEFAULT_PORT = 1883
DEFAULT_TOPIC = "v1/devices/me/telemetry"


def load_config_keys():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base_dir, "config", "keys.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARNING] Không đọc được config/keys.json: {e}")
    return {}


def parse_args():
    cfg = load_config_keys()
    parser = argparse.ArgumentParser(
        description="CoreIoT MQTT Publisher — mô phỏng dữ liệu left_front cho waveshare-screen")
    parser.add_argument("--broker", default=cfg.get("COREIOT_BROKER", DEFAULT_BROKER))
    parser.add_argument("--port", type=int, default=cfg.get("COREIOT_PORT", DEFAULT_PORT))
    parser.add_argument("--token", default=os.environ.get("COREIOT_TOKEN", "") or cfg.get("SENSOR_NODE_DEVICE_TOKEN", ""))
    parser.add_argument("--topic", default=cfg.get("COREIOT_TELEMETRY_TOPIC", DEFAULT_TOPIC))
    parser.add_argument("--distance", type=float, default=None,
                        help="Giá trị cố định (cm). Mặc định: quét sin 15-180cm")
    parser.add_argument("--interval", type=float, default=1.0,
                        help="Chu kỳ publish (giây), mặc định 1.0s")
    return parser.parse_args()


def sweep_cm(t, t_interval):
    cycle = 2 * math.pi * t * t_interval / 40.0
    value = 97.5 + 82.5 * math.sin(cycle)
    return max(15.0, min(180.0, round(value, 1)))


def main():
    args = parse_args()
    if not args.token or args.token.startswith("<"):
        sys.exit("[ERROR] Thiếu token sensor-node. Kiểm tra config/keys.json (SENSOR_NODE_DEVICE_TOKEN).")

    masked = args.token[:3] + "..." + args.token[-3:]
    print("=" * 60)
    print("  CoreIoT Simulator — left_front (demo waveshare-screen)")
    print("=" * 60)
    print(f"Broker:      {args.broker}:{args.port}")
    print(f"Token:       {masked}")
    print(f"Topic:       {args.topic}")
    print(f"Distance:    {'fixed ' + str(args.distance) + 'cm' if args.distance else 'sweep 15-180cm'}")
    print(f"Interval:    {args.interval}s")
    print("=" * 60)

    client = mqtt.Client()
    client.username_pw_set(args.token)
    connected = {}

    def on_connect(c, u, flags, rc):
        connected["rc"] = rc
        print(f"[MQTT] Connect rc={rc} ({'OK' if rc == 0 else 'FAIL'})")

    client.on_connect = on_connect
    try:
        client.connect(args.broker, args.port, keepalive=60)
    except Exception as e:
        sys.exit(f"[ERROR] Không kết nối được broker: {e}")

    client.loop_start()
    deadline = time.time() + 10
    while "rc" not in connected and time.time() < deadline:
        time.sleep(0.2)
    if connected.get("rc") != 0:
        sys.exit("[ERROR] MQTT connect thất bại.")

    try:
        counter = 1
        while True:
            dist = args.distance if args.distance is not None else sweep_cm(counter, args.interval)
            payload = json.dumps({"left_front": dist, "seq": counter,
                                  "timestamp": int(time.time() * 1000)})
            client.publish(args.topic, payload, qos=1)
            print(f"[SEND #{counter}] {payload}")
            counter += 1
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[INFO] Dừng bởi người dùng.")
    finally:
        client.loop_stop()
        client.disconnect()
        print("[MQTT] Đã ngắt kết nối.")


if __name__ == "__main__":
    main()
