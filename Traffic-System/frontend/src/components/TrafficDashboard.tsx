import { Bike, Car, ShieldAlert, Users } from 'lucide-react';
import { useTrafficWebSocket } from '../hook/useTrafficWebsocket';


export const TrafficDashboard: React.FC = () => {
    // เรียกใช้งาน custom hook ยิงไปที่ Go backend 
    const {data, isConnected, isReconnecting} = useTrafficWebSocket({
        url: 'ws://localhost:8080/ws/traffic/gate-1',
        reconnectAttempts: 10,   // ขยายรอบดักรอได้
        reconnectInterval: 2000,
    });

    return (
        <div className="min-h-screen bg-gray-900 text-gray-100 p-6">
            {/* {/* HEADER SECTION & CONNECTION STATUS INDICATOR (REQ-FE-08) */}
            <header className="flex justify-between items-center mb-6 border-b border-gray-800 pb-4">
                <div>
                    <h1 className="text-2xl font-bold tracking-tight text-white">Smart Traffic & Vehicle Monitoring</h1>
                    <p className="text-sm text-gray-400">Camera Source: {data?.camera_id || 'Connecting...'}</p>
                </div>

                <div className="flex items-center gap-2 bg-gray-800 px-4 py-2 rounded-full border border-gray-700">
                    <span className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}/>
                    <span className="text-xs font-medium">
                        {isConnected ? 'Connected' : isReconnecting ? 'Reconnecting...' : 'Disconnected'}
                    </span>
                </div>
            </header>

            {/* REAL-TIME ALERT NOTIFICATION (REQ-FE-05) */}
            {data?.is_congested && (
                <div className="mb-6 flex items-center gap-3 bg-red-900/80 border-2 border-red-500 text-red-100 px-4 py-3 rounded-lg shadow-lg animate-bounce">
                    <ShieldAlert className="w-6 h-6 text-red-400 shrink-0"/>
                    <span className="font-bold uppercase tracking-wider">
                        [ALERT] Traffic Jam Detected at {data.camera_id}! (Cars &gt; 5)
                    </span>
                </div>
            )}

            {/* OVERVIEW CARDS (REQ-FE-03) & SKELETON LOADER (REQ-FE-09) */}
            {!data ? (
                // Skeleton Loader ระหว่างรอ Data เฟรมแรก หรือตอน Backend ล่ม
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 animate-pulse">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="h-32 bg-gray-800 rounded-xl border border-gray-700"/>
                    ))}
                </div>
            ) : (
                // เมื่อมีข้อมูลไหลเข้ามาแล้ว แสดงการ์ดสถิติจริง
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

                    {/* Car Counter */}
                    <div className="bg-gray-800 p-5 rounded-xl border border-gray-700 flex justify-between items-center">
                        <div>
                            <p className="text-sm font-medium text-gray-400">Car Counter</p>
                            <h3 className="text-3xl font-extrabold text-white mt-1">{data.detections.car}</h3>
                        </div>
                        <div className="bg-blue-500/10 p-3 rounded-lg"><Car className="w-8 h-8 text-blue-400"/> </div>
                    </div>

                    {/* Motorcycle Counter */}
                    <div className="bg-gray-800 p-5 rounded-xl border border-gray-700 flex justify-between items-center">
                        <div>
                            <p className="text-sm font-medium text-gray-400">Motorcycle Counter</p>
                            <h3 className="text-3xl font-extrabold text-white mt-1">{data.detections.motorcycle}</h3>
                        </div>
                        <div className="bg-purple-500/10 p-3 rounded-lg">
                        <Bike className="w-8 h-8 text-purple-400"/>
                        </div>
                    </div>

                    {/* Person Counter */}
                    <div className="bg-gray-800 p-5 rounded-xl border border-gray-700 flex justify-between items-center">
                        <div>
                            <p className="text-sm font-medium text-gray-400">Person Counter</p>
                            <h3 className="text-3xl font-extrabold text-white mt-1">{data.detections.person}</h3>
                        </div>
                        <div className="bg-amber-500/10 p-3 rounded-lg">
                            <Users className="w-8 h-8 text-amber-400"/>
                        </div>
                    </div>
                </div>
            )}

            {/* TIMESTAMP UPDATE */}
            {data && (
                <div className="mt-4 text-right text-xs text-gray-500">
                    Last updated: {new Date(data.timestamp).toLocaleDateString()}
                </div>
            )}
        </div>
    );
};