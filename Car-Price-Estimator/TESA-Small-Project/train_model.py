import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score
from xgboost import XGBRegressor
import joblib

print("--- 1. Loading Data ---")
DATA_PATH = os.path.join("data", "Car_Price_Prediction.csv")

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"ไม่พบไฟล์ข้อมูลที่ {DATA_PATH} กรุณาตรวจสอบว่ามีโฟลเดอร์ data และไฟล์ CSV อยู่จริง")

df = pd.read_csv(DATA_PATH)

# เปลี่ยนชื่อคอลัมน์ให้อยู่ในฟอร์แมตระบบของเรา
df = df.rename(columns={
    'Make': 'Brand',
    'Engine Size': 'Engine_Size',
    'Fuel Type': 'Fuel_Type'
})

print("--- 2. Preprocessing & Feature Engineering ---")
# ตัดข้อมูลขยะ (ราคารถที่ต่ำเกินจริง)
df = df[df['Price'] > 10000]

# คำนวณอายุรถจริง ณ ปีปัจจุบัน
CURRENT_YEAR = 2026
df['Car_Age'] = CURRENT_YEAR - df['Year']

# เลือก Features หลักที่จะใช้เทรนโมเดล
categorical_features = ['Brand', 'Model', 'Fuel_Type', 'Transmission']
numerical_features = ['Car_Age', 'Mileage', 'Engine_Size']

X = df[categorical_features + numerical_features]
y = df['Price']

# แบ่งข้อมูล Train 80% / Test 20%
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# สร้าง Preprocessor แปลงข้อความเป็นตัวเลข
preprocessor = ColumnTransformer(
    transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
    ],
    remainder='passthrough'
)

print("--- 3. Training XGBoost Model ---")
model_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('regressor', XGBRegressor(
        n_estimators=400,
        learning_rate=0.04,
        max_depth=5,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42
    ))
])

model_pipeline.fit(X_train, y_train)

# วัดผลลัพธ์
y_pred = model_pipeline.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"📊 ผลการประเมิน: MAE ± {mae:,.2f} บาท | R² Score: {r2 * 100:.2f}%")

print("--- 4. Exporting Model ---")
# สร้างโฟลเดอร์ models เตรียมไว้
os.makedirs("models", exist_ok=True)
MODEL_PATH = os.path.join("models", "car_price_model.joblib")

# บันทึกโมเดลลงไฟล์
joblib.dump(model_pipeline, MODEL_PATH)
print(f"✅ บันทึกไฟล์โมเดลเสร็จสมบูรณ์ไว้ที่: {MODEL_PATH}")