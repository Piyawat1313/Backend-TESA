## Data type Language GO
1. Number --> เป็นตัวเลข
2. String --> เป็นข้อความ
3. Boolean --> true or false
4. Array --> เก็บข้อมูลเป็นชุดๆ ในแต่ละช่อง
5. Slice --> ไม่ต้องประกาศขนาดข้อมูลในการเก็บคล้ายๆ อาเรลิสต์ มีความยืดหยุ่นสูง
6. struct --> เก็บข้อมูลเป็นชุดๆ
7. Pointer --> เป็นตัวชี้ 
8. Function --> ส่วนที่รวบรวมการทำงาน
9. Interface --> ส่วนที่เอาไว้ติดต่อกับส่วนของโปรแกรมอื่นๆ เหมาะกับการใช้งานแบบ Polymorphism
10. Map --> เก็บค่าเป็น key และ values
11. Channel --> ใช้ในการติดต่อสื่อสารกับ Go routeen = มันคือโปรแกรมย่อยๆ

## Language GO 
- ภาษา GO รองรับการทำงานแบบ Concurrency programming สามารถประมวลผลหลายๆงานได้
- Concurrency จะทำงานแบบ asynchronus ทำ 1 CPU มีการแบ่งงานออกเป็นหลายๆงาน
- Parallerism แบ่งงานให้กับ CPU 2 core ปรมวลผลกันแล้วในแต่ละ CPU จะมีการแบ่งงานย่อยๆในนั้น ในส่วนนี้จะเรียกว่า routeen
- Defer ทำงานจากท้ายสุด ใช้ประโยชน์เมื่อจบฟังก์ชั่น การทำงานคล้าย Stack หรือ LIFO


## Web service
- Web protocol ข้อกำหนดมาตรฐานหรือข้อตกลงที่ใช้ในการถ่ายโอนข้อมูลหรือการสื่อสารระหว่างคอมพิวเตอร์ในระบบเครือข่าย
    - HTTP --> standard
    - HTTPS --> มีความปลอดภัยมากขึ้น
        - ต้องมี SSL
    - FTP --> ใช้สำหรับถ่ายโอนข้อมูลไปยังอีก server
- HTTP Request Message
    - Request Line --> URL pattern
    - Headers --> ระบุหัวข้อมูล
    - Body --> ตัวข้อมูล
- HTTP Method --> ใช้การกำหนดประเภทคำขอ
    - GET --> เรียกดูข้อมูล
    - PUT --> update ค่าต่างๆในข้อมูล แก้ไขข้อมูล
    - POST --> เป็นการส่งข้อมูลไปยัง server
    - DELETE --> เป็นการลบข้อมูล
- HTTP Response --> การตอบกลับของฝั่ง server
    - Status code --> ฝั่ง server คอยบอกสถานะว่าตอนนี้เป็นอย่างไรบ้าง
        - 200 --> success
        - 300 --> Redirection เปลี่ยนเส้นทาง
        - 400 --> Client Error มีข้อผิดพลาดฝั่ง Client
        - 500 --> Server Error มีข้อผิดพลาดฝั่ง server

## Handler
- http.handle --> จับคู่ Handle ที่มี pattern เหมือนกัน
- http.HandlerFunc --> จับคู่ Handle ที่มีฟังก์ชันเหมือนกัน

## JSON
- เป็นรูปแบบการสื่อสารระหว่างโปรแกรม มันเก็บค่าเป็น Key, Values 2 ตัวนี้ต้องเก็บเป็น String เท่านั้น

```GO
    Func Marshal(v interface{}) ([]byte, error)
    Func Unmarshal(data []byte, v interface{}) error
```

- json.Marshal --> ทำการเปลี่ยนตัว Object ให้กลายมาเป็น Json

- json.Unmarshal --> เป็นตัวทีเอาไว้รับข้อมูลแบบ 
Json มีการ return ออกไปเป็น Object and error

## URL Path Pattern
- เส้นทางการทำงานหรือเรียกอีกอย่างว่า Routes เป็นตัวช่วยที่พาเราไปหาข้อมูลที่เราต้องการ
    - Static Routes --> เป็น URL แบบคงที่ ใช้กับข้อมูลภาพรวมทั้งหมด เช่น
        - /course --> ดูข้อมูลทั้งหมดที่อยู่ใน course
        - /devlab --> ใช้ดูข้อมูลทั้งหมด
    - Dynamic or Parametric Routes --> เป็น Path แบบตัวเลขหรือข้อมูลเฉพาะ ใช้ดึงข้อมูลเฉพาะ
        - /course/101 --> ดูข้อมูลของ course ที่ ID 101 
        - /devlab/task/579 --> แสดงข้อมูลในแบบฝึกหัดใน task นั้นๆ

## Middleware
- เป็นตัวกลางระหว่าง client --> server หรือตัวกลางระหว่าง server --> server และเป็นตัวกลางระหว่าง handleRequest --> handleResponse
- เหมาะสำหรับการทำ logging


# CORS
- การแบ่งปันทรัพยากรณ์ร่วมกัน 

## วิธีการประกาศตัวแปร
```GO
var numberInt, numberInt2 int = 1000, 1000
var msg string = "Hello World"
```

