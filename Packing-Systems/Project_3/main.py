import cv2
import numpy as np
import onnxruntime as ort
import json
import paho.mqtt.client as mqtt

# ==========================================
# [ ] 3.1 & 3.5: ตั้งค่า MQTT Publisher
# ==========================================
# กำหนด Host เป็น "mqtt-broker" ตามที่โจทย์ระบุ 
# (แต่ถ้าทดสอบในเครื่องตัวเองเดี่ยวๆ ให้เปลี่ยนเป็น "localhost" ชั่วคราวก่อน)
MQTT_BROKER = "mqtt-broker" 
MQTT_PORT = 1883
MQTT_TOPIC = "gate/inspection/plate"

# สร้าง Client และเชื่อมต่อ (ใส่ try-except ไว้เผื่อรันทดสอบแล้วยังไม่ได้เปิด Broker)
client = mqtt.Client()
try:
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    print("Connected to MQTT Broker.")
except Exception as e:
    print(f"MQTT Connection warning: {e} (Testing locally?)")

# ==========================================
# [ ] 3.3: โหลดไฟล์ ONNX (Inference Session)
# ==========================================
print("Loading ONNX model...")
session = ort.InferenceSession("license_plate.onnx", providers=['CPUExecutionProvider'])
input_name = session.get_inputs()[0].name

# ==========================================
# [ ] 3.2: Pre-processing เตรียมภาพก่อนเข้าโมเดล
# ==========================================
image_path = "test.jpg" # หาภาพรถมา 1 ภาพตั้งชื่อ test.jpg ไว้ในโฟลเดอร์เดียวกัน
img = cv2.imread(image_path)
original_h, original_w = img.shape[:2]

# 1. ปรับขนาดภาพเป็น 640x640
img_resized = cv2.resize(img, (640, 640))
# 2. แปลงสี BGR (ของ OpenCV) เป็น RGB
image_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
# 3. Normalize ค่าสี (0-1) และปรับโครงสร้างเป็น (Batch, Channel, Height, Width)
image_data = np.array(image_rgb) / 255.0 
image_data = np.transpose(image_data, (2, 0, 1))  
input_tensor = np.expand_dims(image_data, axis=0).astype(np.float32)

# ==========================================
# [ ] 3.3: รัน Inference
# ==========================================
print("Running inference...")
outputs = session.run(None, {input_name: input_tensor})
predictions = outputs[0] # ได้ผลลัพธ์เป็น Tensor

# ==========================================
# [ ] 3.4: Post-processing (NMS และ Crop ภาพ)
# ==========================================
predictions = np.squeeze(predictions).T 
boxes = []
scores = []

# คัดกรองเบื้องต้น
for row in predictions:
    score = np.max(row[4:]) # ค่า Confidence
    if score > 0.5: # เอาที่มั่นใจเกิน 50%
        cx, cy, w, h = row[0:4]
        
        # แปลงสัดส่วนพิกัดกลับมาเป็นขนาดภาพ 640x640
        x = int(cx - w / 2)
        y = int(cy - h / 2)
        boxes.append([x, y, int(w), int(h)])
        scores.append(float(score))

# ทำ Non-Maximum Suppression (NMS) ลบกรอบที่ซ้อนทับกัน
indices = cv2.dnn.NMSBoxes(boxes, scores, score_threshold=0.5, nms_threshold=0.4)

if len(indices) > 0:
    for i in indices.flatten():
        box = boxes[i]
        score = scores[i]
        x, y, w, h = box
        
        # แปลงพิกัดจาก 640x640 กลับไปเป็นสัดส่วนภาพต้นฉบับจริง เพื่อทำการตัดภาพ (Crop)
        scale_x = original_w / 640
        scale_y = original_h / 640
        real_x, real_y = int(x * scale_x), int(y * scale_y)
        real_w, real_h = int(w * scale_x), int(h * scale_y)
        
        print(f"Detected License Plate! Bounding Box: {[real_x, real_y, real_w, real_h]}, Confidence: {score:.2f}")
        
        # ตัดภาพ (Crop) เฉพาะป้ายทะเบียน
        # (ป้องกันค่าพิกัดติดลบหรือล้นขอบภาพ)
        crop_y1, crop_y2 = max(0, real_y), min(original_h, real_y + real_h)
        crop_x1, crop_x2 = max(0, real_x), min(original_w, real_x + real_w)
        cropped_plate = img[crop_y1:crop_y2, crop_x1:crop_x2]
        
        # บันทึกรูปที่ตัดแล้วเพื่อเช็กความถูกต้อง
        cv2.imwrite("cropped_plate_result.jpg", cropped_plate)
        print("Saved cropped image as 'cropped_plate_result.jpg'")
        
        # ==========================================
        # [ ] 3.5: ส่งข้อมูลผ่าน MQTT Publisher
        # ==========================================
        payload = {
            "detected": "license_plate",
            "confidence": round(score, 2),
            "bbox": [real_x, real_y, real_w, real_h]
        }
        
        print("Publishing to MQTT:", json.dumps(payload))
        try:
            client.publish(MQTT_TOPIC, json.dumps(payload))
            print("MQTT Publish Success!")
        except Exception as e:
            print("Could not publish to MQTT.")
else:
    print("No license plate detected.")

print("Process finished.")