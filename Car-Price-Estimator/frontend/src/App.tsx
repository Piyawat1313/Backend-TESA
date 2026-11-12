import { useState } from "react"
import {useForm} from "react-hook-form";
import {zodResolver} from "@hookform/resolvers/zod";
import axios from "axios";
import { Car, Gauge, Cpu, Calendar, RefreshCw, AlertCircle, Loader2 } from "lucide-react";
import './App.css'
import { carFormSchema, predictCarPrice, type CarFormData } from "./services/api";

function App() {
  // state สำหรับจัดการ UI & Form
  const [brand, setBrand] = useState("");
  const [year, setYear] = useState("");
  const [mileage, setMileage] = useState("");
  const [engineSize, setEngineSize] = useState("");

  // state สำหรับจำลองสถานะระบบ ค่อยเอาไปเชื่อม API จริง
  const [isLoading, setIsloading] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [estimatedPrice, setEstimatedPrice] = useState<number | null>(null);

  // เรียกใช้ React-hook-form ร่วมกับ zodResolver
  const {
    register,
    handleSubmit, 
    reset,
    formState: {errors},
  } = useForm<CarFormData>({
    resolver: zodResolver(carFormSchema) as any,
    defaultValues: {
      brand: "", 
      model_name: "",
      year: "" as unknown as number, 
      mileage: "" as unknown as number, 
      engine_size: "" as unknown as number,
      fuel_type: "",
      transmission: ""
    },
  });


  // ตัวเลือก dropdown สำหรับ UI 
  const currentYear = 2026;
  const years = Array.from({ length: 27 }, 
    (_, i) => currentYear - i);

  
  const brands = ["Toyota", "Honda", "Nissan", "Mazda", "Mitsubishi", "Ford", "Isuzu"];
  const models = ["Yaris ATIV", "City", "Almera", "Mazda2", "Attrage", "Ranger", "D-Max"]
  const fuels = ["Diesel", "Gasohol", "LPG", "NGV", "LNG"];
  const transmissions = ["Automatic", "Manual", "Hybrid"];

  // ฟังก์ชั่น Submit ที่จะทำงานเมื่อตรวจผ่าน
  const onSubmit = async (formData: CarFormData) => {
    setIsloading(true);
    setApiError(null);
    setEstimatedPrice(null);

    try {
      // ยิงไปหา backend
      const result = await predictCarPrice(formData);

      if(result.status === "success" && result.data){
        setEstimatedPrice(result.data.estimated_price_thb);
      }
      else{
        setApiError("รูปแบบข้อมูลที่ส่งกลับมาจาก server ไม่ถูกต้อง");
      }
    } catch (err: any) {
      
      // ดักจับ Error 400 or 500 from backend
      if(axios.isAxiosError(err) && err.response){
        setApiError(err.response.data?.message || `เกิดข้อผิดพลาดจาก server (${err.response.status})`);
      }
      else{
        setApiError("ไม่สามารถเชื่อมต่อกับ Server ได้ กรุณาตรวจสอบระบบหลังบ้านด้วย");
      }
    }finally{
      setIsloading(false);
    }
  };




  // ฟังก์ชั่นล้างค่าในฟอมเพื่อเริ่มประเมินใหม่
  const handleReset = () => {
    reset(); // สั่งรีเซ็ตค่าใน react-hook-form กลับไปเป็นค่าเริ่มต้น

    setEstimatedPrice(null);
    setApiError(null);
  };


  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">

      {/* Layout Navbar Header */}
      <header className="bg-slate-900 text-white shadow-md">
          <div className="max-w-7xl mx-auto px-4 py-4 flex items-center gap-3">
              <div className="bg-blue-600 p-2 rounded-lg">
                  <Car className="h-6 w-6 text-white"/>
              </div>

              <div>
                  <h1 className="text-xl font-bold tracking-tight">Smart Used Car Price Estimator</h1>
                  <p className="text-xs text-slate-400">ระบบประเมินราคารถยนต์มือสองสำหรับพนักงาน</p>
              </div>
          </div>
      </header>


      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 md:p-8 grid grid-cols-1 md:grid-cols-2 gap-8">

          {/* Car Estimator Form component ฝั่งซ้าย */}
          <section className="bg-white p-6 rounded-2xl shadow-xs border border-slate-200">
              <h2 className="text-lg font-semibold text-slate-800 mb-6 flex items-center gap-2">ข้อมูลสเปครถยนต์</h2>

              {/* ผูกฟังก์ชั่น onSubmit ของเราเข้ากับ handleSubmit */}
              <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
                  
                  {/* Brand dropdown */}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">ยี่ห้อรถยนต์</label>
                    
                    <div className="relative">
                        <select
                          {...register("brand")}
                          className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          >
                            <option value="">--เลือกยี่ห้อรถ --</option>
                            {brands.map((b) => (
                              <option key={b} value={b}>{b}</option>
                            ))}
                          </select>

                          {/* error กรณีที่ไม่ได้เลือกยี่ห้อรถ */}
                          {errors.brand && <p className="text-xs text-red-500 mt-1">{errors.brand.message}</p>}
                    </div>
                  </div>

                  {/* model Dropdown */}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">รุ่นรถยนต์</label>
                    
                    <div className="relative">
                        <select
                          {...register("model_name")}
                          className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          >
                            <option value="">--เลือกรุ่นรถยนต์ --</option>
                            {models.map((m) => (
                              <option key={m} value={m}>{m}</option>
                            ))}
                          </select>

                          {/* error กรณีที่ไม่ได้เลือกรุ่นรถ */}
                          {errors.model_name && <p className="text-xs text-red-500 mt-1">{errors.model_name.message}</p>}
                    </div>
                  </div>

                  {/* Year Dropdown */}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">ปีที่จดทะเบียน</label>
                    <div className="relative">
                        <select
                          {...register("year")}
                          className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          >
                            <option value="">-- เลือกปี ค.ศ --</option>
                            {years.map((y) => (
                              <option key={y} value={y}>{y}</option>
                            ))}
                          </select>

                          {/* error กรณีที่ใส่ปีที่ต่ำกว่า 1900 */}
                          {errors.year && <p className="text-xs text-red-500 mt-1">{errors.year.message}</p>}
                    </div>
                  </div>

                  {/* mileage Input */}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">เลขไมล์สะสม (Mileage - Km)</label>
                    <div className='relative rounded-md shadow-xs'>
                        <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <Gauge className="h-5 w-5 text-slate-400"/>
                        </div>
                        <input 
                          type="number" 
                          {...register("mileage")}
                          placeholder="ตัวอย่าง: 45000"
                          className="w-full border border-slate-300 rounded-lg pl-10 pr-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                        />
                    </div>

                    {/* error กรณีที่ใส่เลขกิโลสะสมติดลบ */}
                    {errors.mileage && <p className="text-xs text-red-500 mt-1">{errors.mileage.message}</p>}
                  </div>

                  {/* EngineSize */}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">ขนาดเครื่องยนต์ ซีซี</label>
                    <div className="relative rounded-md shadow-xs">
                      <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                        <Cpu className="h-5 w-5 text-slate-400"/>  
                      </div>
                      <input 
                      type="number"
                      {...register("engine_size")}
                      placeholder="ตัวอย่าง: 1800"
                      className="w-full border border-slate-300 rounded-lg pl-10 pr-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    />
                    </div>

                    {/* error กรณีไม่ได้กรอกข้อมูลหรือใส่ตัวเลขติดลบ */}
                    {errors.engine_size && <p className="text-xs text-red-500 mt-1">{errors.engine_size.message}</p>}
                  </div>

                  
                  {/* Fuel น้ำมันเชื้อเพลิง */}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">น้ำมันเชื้อเพลิง</label>
                    
                    <div className="relative">
                        <select
                          {...register("fuel_type")}
                          className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          >
                            <option value="">--เลือกประเภทเชื้อเพลิง --</option>
                            {fuels.map((f) => (
                              <option key={f} value={f}>{f}</option>
                            ))}
                          </select>

                          {/* error กรณีที่ไม่ได้เลือกยี่ห้อรถ */}
                          {errors.fuel_type && <p className="text-xs text-red-500 mt-1">{errors.fuel_type.message}</p>}
                    </div>
                  </div>
                  

                  {/* Transmission  ระบบเกียร์*/}
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">ระบบเกียร์</label>
                    
                    <div className="relative">
                        <select
                          {...register("transmission")}
                          className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          >
                            <option value="">--เลือกระบบเกียร์ --</option>
                            {transmissions.map((t) => (
                              <option key={t} value={t}>{t}</option>
                            ))}
                          </select>

                          {/* error กรณีที่ไม่ได้เลือกยี่ห้อรถ */}
                          {errors.transmission && <p className="text-xs text-red-500 mt-1">{errors.transmission.message}</p>}
                    </div>
                  </div>

                  {/* Submit Input */}
                  <button
                    type="submit"
                    disabled={isLoading}
                    className="w-full mt-2 bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 px-4 rounded-lg shadow-sm transition duration-150 flex justify-center gap-2 cursor-pointer disabled:bg-blue-400 disabled:cursor-not-allowed"
                    >
                      {isLoading ? (
                        <>
                        <Loader2 className="h-5 w-5 animate-spin"/>
                        กำลังคำนวณราคาประเมิน...
                        </>
                      ) : (
                        "คำนวณราคากลางทันที"
                      )}
                  </button>
              </form>
          </section>

          {/* หน้อจอผลลัพธิ์อยู่ทางขวา */}
          <section className="flex flex-col justify-center">
              
              {/* State Error brand */}
              {apiError && (
                <div className="mb-4 p-4 bg-red-50 border-l-4 border-red-500 rounded-r-xl flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-red-500 shrink-0 mt-0.5"/>
                  <div>
                    <h3 className="text-sm font-semibold text-red-800">เกิดข้อผิดพลาดในการตรวจสอบ</h3>
                    <p className="text-sm text-red-700 mt-0.5">{apiError}</p>
                  </div>
                </div>
              )}

              {/* State Initial / idle ตอนเปิดเว็บแรกๆ ยังไม่ได้กดคำนวณ */}
              {!isLoading && !estimatedPrice && (
                <div className="text-center p-8 border-2 border-dashed border-slate-300 rounded-2xl bg-slate-50 text-slate-500">
                  <Car className="h-12 w-12 mx-auto text-slate-300 mb-3"/>
                  <p className="text-base font-medium">รอการป้อนข้อมูลจากพนักงาน</p>
                  <p className="text-xs text-slate-400 mt-1">กรอกข้อมูลสเปครถยนต์ฝั่งซ้ายมือเพื่อคำนวณราคากลางที่ควรรับซื้อ</p>
                </div>
              )}

              {/* ส่วนของการประมวลผล */}
              {isLoading && (
                <div className="bg-white p-8 rounded-2xl shadow-xs border border-slate-200 animate-pulse space-y-4">
                  <div className="h-4 bg-slate-200 rounded-sm w-1/3"></div>
                  <div className="h-12 bg-slate-200 rounded-lg w-full"></div>
                  <div className="h-4 bg-slate-200 rounded-sm w-1/2"></div>
                  <div className="h-10 bg-slate-200 rounded-lg w-1/4 pt-4"></div>
                </div>
              )}

              {/* แสดงผลราคากลางที่ได้จาก model */}
              {!isLoading && estimatedPrice !== null && (
                <div className="bg-linear-to-br from-slate-900 text-white p-8 rounded-2xl shadow-xl border border-slate-700 relative overflow-hidden">
                  <div className="absolute top-0 right-0 p-6 opacity-10">
                      <Car className="h-32 w-32"/>
                  </div>

                  <span className="bg-blue-500/20 text-blue-400 text-xs font-semibold px-2.5 py-1 rounded-sm uppercase tracking-wider">
                    ราคาประเมินแนะนำ
                  </span>
                  
                  <h3 className="text-slate-400 text-sm mt-4 font-medium">ราคากลางที่ควรรับซื้อ (บาท)</h3>

                  {/* เน้นตัวเลขใหญ่ ชัดเจน มีคอมมาคั่นอ่านง่าย */}
                  <p className="text-4xl md:text-5xl font-black text-blue-400 my-3 tracking-tight">
                    {estimatedPrice.toLocaleString()}
                    <span className="text-xl font-normal text-white">บาท</span>
                  </p>

                  <div className="border-t border-slate-700/60 pt-4 mt-6 flex flex-wrap gap-x-6 gap-y-2 text-xs text-slate-400">
                    <div className="flex items-center gap-1.5">
                        <Calendar className="h-3.5 w-3.5"/> {brand} ปี {year}
                    </div>
                    <div>•</div>
                    <div>ไมล์: {parseInt(mileage).toLocaleString()} กม.</div>
                    <div>•</div>
                    <div>เครื่องยนต์: {engineSize} ซีซี</div>
                  </div>

                  {/* ปุ่มเคลียค่าเพื่อประเมินรถคันใหม่ */}
                  <button
                    onClick={handleReset}
                    className="mt-6 w-full sm:w-auto bg-slate-800 hover:bg-slate-700 border border-slate-600 text-slate-200 font-medium text-sm py-2.5 px-4 rounded-lg transition flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <RefreshCw className="h-4 w-4"/>
                    ประเมินราคารถคันใหม่
                  </button>
                </div>
              )}
          </section>
      </main>

      {/* LAYOUT FOOTER */}
      <footer className="bg-slate-100 border-t border-slate-200 py-4 text-center text-xs text-slate-500">
        &copy: 2026 Smart Car Price Estimator Platform. All rights reserved.
      </footer>
    </div>
  );
}

export default App
