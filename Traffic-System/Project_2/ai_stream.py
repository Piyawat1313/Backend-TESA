import cv2
import json
import time
from datetime import datetime, timezone
from ultralytics import YOLO
import paho.mqtt.client as mqtt

# ตั้งค่า Broker
# MQTT_BROKER = "test.mosquitto.org"
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "traffic/gate-1"

# ฟังก์ชันจัดการเมื่อเชื่อมต่อสำเร็จหรือมีการเชื่อมต่อใหม่ (Auto-reconnect)
def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print(f"เชื่อมต่อ MQTT Broker ({MQTT_BROKER}:{MQTT_PORT}) สำเร็จ!")
    else:
        print(f"เชื่อมต่อ MQTT Broker ไม่สำเร็จ รหัส: {reason_code}")

# ฟังก์ชันแจ้งเตือนเมื่อหลุดการเชื่อมต่อจาก Broker
def on_disconnect(client, userdata, disconnect_flags, reason_code, properties=None):
    if reason_code != 0:
        print("ขาดการเชื่อมต่อจาก MQTT Broker ระบบจะพยายามเชื่อมต่อใหม่เบื้องหลังอัตโนมัติ")

# ตั้งค่า MQTT Client (API v2)
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.on_connect = on_connect
mqtt_client.on_disconnect = on_disconnect

# ==========================================================
# [ ] 5.1 ระบบป้องกันโปรแกรมพังในการเชื่อมต่อครั้งแรก
# ==========================================================
try:
    print(f"⏳ กำลังเชื่อมต่อไปยัง {MQTT_BROKER}...")
    # ตั้งค่า Reconnect Delay ให้ระบบลองเชื่อมต่อใหม่เรื่อยๆ หากอินเทอร์เน็ตหลุด
    mqtt_client.reconnect_delay_set(min_delay=1, max_delay=10)
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    mqtt_client.loop_start()  # รันลูปเบื้องหลังแบบ Non-blocking
except Exception as e:
    print(f"เริ่มต้นเชื่อมต่อ MQTT ไม่สำเร็จ ({e}) ระบบเข้าสู่โหมด Standalone (รันวิดีโอต่อโดยไม่ล่ม)")

def main():
    model = YOLO('yolov8n.pt')
    
    video_path = "mp4/high_way.mp4"
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: ไม่สามารถเปิดไฟล์วิดีโอ {video_path} ได้")
        return

    print("เริ่มต้นสตรีม AI ประมวลผลและส่งข้อมูล")

    last_publish_time = 0
    PUBLISH_INTERVAL = 1.0

    # ใช้ try-finally ของ Python เพื่อรับประกันการคลีนโค้ด (ข้อ 5.3) เสมอไม่ว่าจะเกิดอะไรขึ้น
    try:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break
                
            results = model(frame, stream=True)
            
            current_counts = {"car": 0, "motorcycle": 0, "person": 0}
            
            for result in results:
                for box in result.boxes:
                    class_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    class_name = model.names[class_id]
                    
                    if class_name in current_counts:
                        current_counts[class_name] += 1
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.putText(frame, f"{class_name} {conf:.2f}", (x1, y1 - 10), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            # ==========================================================
            # [ ] 5.1 ครอบโค้ดส่วนส่งข้อมูล MQTT ด้วย try-except
            # ==========================================================
            current_time = time.time()
            if current_time - last_publish_time >= PUBLISH_INTERVAL:
                last_publish_time = current_time
                
                iso_timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                payload_dict = {
                    "camera_id": "gate-1",
                    "timestamp": iso_timestamp,
                    "detections": current_counts
                }
                json_payload = json.dumps(payload_dict)
                
                # ตรวจสอบและส่งข้อความอย่างปลอดภัย ไม่ให้กระทบเฟรมวิดีโอ
                try:
                    if mqtt_client.is_connected():
                        mqtt_client.publish(MQTT_TOPIC, json_payload)
                        print(f"📤 [MQTT Publish]: {json_payload}")
                    else:
                        print(f"⌛ [Offline Mode]: นับได้ {current_counts} (รอเชื่อมต่อ Broker ใหม่...)")
                except Exception as mqtt_err:
                    print(f"⚠️ ข้ามการ Publish ชั่วคราวเนื่องจากข้อผิดพลาดเครือข่าย: {mqtt_err}")

            y_offset = 30
            for class_name, count in current_counts.items():
                cv2.putText(frame, f"{class_name}: {count}", (20, y_offset), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                y_offset += 25

            cv2.imshow("Smart Traffic Monitoring - AI Stream Filtered", frame)
            
            if cv2.waitKey(30) & 0xFF == ord('q'):
                break

    finally:
        # ==========================================================
        # [ ] 5.3 คลีนโค้ดและเตรียมส่งมอบ (Clean Up)
        # ==========================================================
        print("กำลังคืนทรัพยากรกล้องและปิดการเชื่อมต่อ...")
        cap.release()
        cv2.destroyAllWindows()
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        print("คลีนระบบเรียบร้อย จบการทำงานอย่างสมบูรณ์")

if __name__ == "__main__":
    main()