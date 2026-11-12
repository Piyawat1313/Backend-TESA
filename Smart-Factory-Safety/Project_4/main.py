import cv2
import numpy as np
import onnxruntime as ort
import time
import threading
import json
import uuid
import paho.mqtt.client as mqtt
import os
from queue import Queue
from datetime import datetime, timezone

# จำกัด Thread ของ OpenCV
cv2.setNumThreads(2)

# =====================================================================
# CONFIGURATION: AI & ZONE
# =====================================================================
MODEL_PATH = os.getenv("MODEL_PATH", "yolov8n.onnx")          
VIDEO_SOURCE = os.getenv("VIDEO_SOURCE" ,"../Project 4 - Video")  

HEADLESS = os.getenv("HEADLESS", "0") == "1"
LOOP_VIDEO = os.getenv("LOOP_VIDEO", "0") == "1"

INPUT_WIDTH = 640                  
INPUT_HEIGHT = 640                 

CLASS_NAMES = ["person", "helmet", "no-helmet"] 
CLASS_COLORS = {
    "person": (255, 0, 0),
    "helmet": (0, 255, 0),
    "no-helmet": (0, 0, 255)
}

# 🛑 พิกัด Danger Zone ใหม่
DANGER_ZONE_PTS = np.array([
    [50, 100],   
    [700, 100],   
    [700, 680],  
    [50, 680]    
], np.int32)

# =====================================================================
# CONFIGURATION: MQTT & PAYLOAD
# =====================================================================
MQTT_BROKER = os.getenv("MQTT_BROKER", "broker.emqx.io")
MQTT_PORT = 1883
MQTT_TOPIC = "factory/alert/zone-1"
CAMERA_ID = "CAM_01"

print(f"กำลังเชื่อมต่อ MQTT Broker: {MQTT_BROKER} ...")
mqtt_client = mqtt.Client()
# mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)

while True:
    try:
        mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
        break
    except:
        print(f"รอ MQTT Broker... ({e})")
        time.sleep(2)

mqtt_client.loop_start()  # รัน MQTT Network loop ในแบคกราวด์

# ตัวแปรสำหรับ Cooldown Logic
COOLDOWN_SECONDS = 3.0
last_alert_time = 0.0

# =====================================================================
# INITIALIZATION
# =====================================================================
print("กำลังโหลดโมเดล ONNX Runtime...")
opts = ort.SessionOptions()
opts.intra_op_num_threads = 4
session = ort.InferenceSession(MODEL_PATH, sess_options=opts, providers=['CPUExecutionProvider'])
input_name = session.get_inputs()[0].name

frame_queue = Queue(maxsize=1)
results_queue = Queue(maxsize=1)
running = True

# =====================================================================
# THREAD 1: AI INFERENCE WORKER
# =====================================================================
def ai_worker():
    global running
    while running:
        if frame_queue.empty():
            time.sleep(0.001)
            continue

        frame_to_process = frame_queue.get()
        img_height, img_width = frame_to_process.shape[:2]

        resized_img = cv2.resize(frame_to_process, (INPUT_WIDTH, INPUT_HEIGHT))
        rgb_img = cv2.cvtColor(resized_img, cv2.COLOR_BGR2RGB)
        input_blob = np.expand_dims(rgb_img.transpose(2, 0, 1), axis=0).astype(np.float32) / 255.0

        outputs = session.run(None, {input_name: input_blob})
        predictions = np.squeeze(outputs[0]).T

        scores = predictions[:, 4:]
        class_ids = np.argmax(scores, axis=1)
        confidences = scores[np.arange(len(scores)), class_ids]

        mask = (confidences > 0.35) & (class_ids == 0)
        predictions = predictions[mask]
        confidences = confidences[mask]
        class_ids = class_ids[mask]

        boxes, indices = [], []
        if len(predictions) > 0:
            x_factor = img_width / INPUT_WIDTH
            y_factor = img_height / INPUT_HEIGHT
            x_center, y_center, w, h = predictions[:, 0], predictions[:, 1], predictions[:, 2], predictions[:, 3]
            lefts = ((x_center - w / 2) * x_factor).astype(int)
            tops = ((y_center - h / 2) * y_factor).astype(int)
            widths = (w * x_factor).astype(int)
            heights = (h * y_factor).astype(int)

            for l, t, w_b, h_b in zip(lefts, tops, widths, heights):
                boxes.append([l, t, w_b, h_b])
            indices = cv2.dnn.NMSBoxes(boxes, confidences.tolist(), score_threshold=0.35, nms_threshold=0.45)

        if results_queue.full():
            try: results_queue.get_nowait()
            except: pass
        results_queue.put((boxes, confidences.tolist(), class_ids.tolist(), indices))

ai_thread = threading.Thread(target=ai_worker, daemon=True)
ai_thread.start()

# =====================================================================
# MAIN THREAD: VIDEO + LOGIC + MQTT
# =====================================================================
cap = cv2.VideoCapture(VIDEO_SOURCE)
if not cap.isOpened():
    print("Error: ไม่สามารถเปิดไฟล์วิดีโอได้")
    running = False
    exit()

video_fps = cap.get(cv2.CAP_PROP_FPS)
if video_fps <= 0 or np.isnan(video_fps): video_fps = 30.0
video_duration = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / video_fps

if not HEADLESS:
    cv2.namedWindow("Smart Factory CCTV - AI Inference", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Smart Factory CCTV - AI Inference", 1280, 720)

start_time = time.time()
prev_time = time.time()
latest_results = ([], [], [], [])

while True:
    current_real_time = time.time()
    elapsed_time = current_real_time - start_time
    if elapsed_time >= video_duration:
        if LOOP_VIDEO:
            start_time = time.time()
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        break

    target_frame = int(elapsed_time * video_fps)
    current_pos = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
    if target_frame > current_pos + 1:
        cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)

    ret, frame = cap.read()
    if not ret: break
    frame = cv2.resize(frame, (1280, 720))

    # วาดโซน
    overlay = frame.copy()
    cv2.fillPoly(overlay, [DANGER_ZONE_PTS], (0, 0, 200))
    cv2.addWeighted(overlay, 0.25, frame, 0.75, 0, frame)
    cv2.polylines(frame, [DANGER_ZONE_PTS], True, (0, 0, 255), 2)

    if frame_queue.full():
        try: frame_queue.get_nowait()
        except: pass
    frame_queue.put(frame)

    if not results_queue.empty():
        latest_results = results_queue.get()
    boxes, confidences, class_ids, indices = latest_results

    Is_Alert = False  
    alert_details = None # เก็บข้อมูลชั่วคราวสำหรับส่ง MQTT

    if len(indices) > 0:
        for i in indices:
            index = i[0] if isinstance(i, (list, np.ndarray)) else i
            box = boxes[index]
            left, top, width, height = box[0], box[1], box[2], box[3]
            
            class_name = CLASS_NAMES[class_ids[index]]
            conf_score = confidences[index]
            color = CLASS_COLORS.get(class_name, (0, 255, 255))
            
            alert_types = []

            # เช็คหมวก
            if class_name == "no-helmet":
                alert_types.append("NO_HELMET")
                color = (0, 0, 255)

            # เช็คการบุกรุก
            foot_x = int(left + width / 2)
            foot_y = int(top + height)
            is_inside = cv2.pointPolygonTest(DANGER_ZONE_PTS, (foot_x, foot_y), False) >= 0

            if is_inside:
                alert_types.append("ZONE_INTRUSION")
                color = (0, 0, 255)
                cv2.circle(frame, (foot_x, foot_y), 6, (0, 0, 255), -1)

            # ถ้าพบความผิดปกติใดๆ
            if alert_types:
                Is_Alert = True
                # เก็บข้อมูลกล่องแรกที่ผิดปกติเพื่อส่งเข้า JSON Payload
                if not alert_details:
                    alert_details = {
                        "type": "_AND_".join(alert_types),
                        "class": class_name,
                        "confidence": float(conf_score),
                        "bbox": [int(left), int(top), int(width), int(height)]
                    }
                alert_text = " + ".join(alert_types)
                cv2.putText(frame, alert_text, (left, top - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            # วาด Box
            cv2.rectangle(frame, (left, top), (left + width, top + height), color, 2)
            label = f"{class_name}: {conf_score:.2f}"
            (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(frame, (left, top - label_h - 5), (left + label_w, top), color, -1)
            cv2.putText(frame, label, (left, top - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # =================================================================
    # [ To-Do ]: MQTT Payload & Cooldown Logic
    # =================================================================
    if Is_Alert and alert_details:
        cv2.rectangle(frame, (0, 0), (1280, 50), (0, 0, 220), -1)
        cv2.putText(frame, "SYSTEM ALERT: ANOMALY DETECTED!", (350, 35), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        
        # เช็ค Cooldown 3 วินาที ป้องกันการสแปม Backend
        current_clock = time.time()
        if current_clock - last_alert_time >= COOLDOWN_SECONDS:
            # 1. จัดโครงสร้าง JSON ขนาดเล็ก (Lightweight IoT Standard)
            payload = {
                "event_id": str(uuid.uuid4()),        # สร้าง ID ไม่ซ้ำกัน
                "camera_id": CAMERA_ID,
                "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),      # เวลา Unix Time
                "alert_type": alert_details["type"],  # เช่น ZONE_INTRUSION หรือ NO_HELMET
                "object": {
                    "class": alert_details["class"],
                    "confidence": round(alert_details["confidence"], 2),
                    "bbox": alert_details["bbox"]     # [x, y, w, h]
                }
            }
            json_data = json.dumps(payload)
            
            # 2. ยิง MQTT Payload (QoS=1 ยืนยันการส่ง)
            mqtt_client.publish(MQTT_TOPIC, json_data, qos=1)
            print(f"[MQTT PUB] 🚀 ส่งแจ้งเตือนสำเร็จ: {json_data}")
            
            # 3. อัปเดตเวลาล่าสุดที่ส่ง
            last_alert_time = current_clock

    current_time = time.time()
    fps = 1.0 / (current_time - prev_time) if (current_time - prev_time) > 0 else 0
    prev_time = current_time

    cv2.putText(frame, f"FPS: {fps:.1f} | Real Time: {elapsed_time:.1f}s", (20, 700), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    if not HEADLESS:
        cv2.imshow("Smart Factory CCTV - AI Inference", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

        # next_frame_time = (current_pos + 1) / video_fps
        # sleep_delay = next_frame_time - (time.time() - start_time)
        # if sleep_delay > 0: time.sleep(sleep_delay)

running = False
mqtt_client.loop_stop()
mqtt_client.disconnect()
cap.release()

if not HEADLESS:
    cv2.destroyAllWindows()

print(f"✅ ปิดระบบเสร็จสิ้น! เวลารวมที่ใช้จริง: {time.time() - start_time:.2f} วินาที")