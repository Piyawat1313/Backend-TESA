import { useCallback, useEffect, useRef, useState } from "react";


// สร้างโครงสร้างข้อมูล
export interface TrafficData {
    camera_id: string;
    timestamp: string;
    detections:{
        car: number;
        motorcycle: number;
        person: number;
    };
    is_congested: boolean;
}

interface WebSocketHookOptions{
    url: string;
    reconnectAttempts?: number;
    reconnectInterval?: number;
}

export function useTrafficWebSocket({
    url,
    reconnectAttempts = 5,
    reconnectInterval = 3000,
}: WebSocketHookOptions){
    // State สำหรับเก็บข้อมูล และการเชื่อมต่อ
    const [data, setData] = useState<TrafficData | null> (null);
    const [isConnected, setIsConnected] = useState<boolean>(false);
    const [isReconnecting, setIsReconnecting] = useState<boolean>(false);

    // ใช้ useRef เพื่อเก็บ Instance ของ Websocket และ รอบการ Reconnect ไม่ให้หลุดตอน Re-render
    const ws = useRef<WebSocket | null>(null);
    const countRef = useRef<number>(0);
    const reconnectTimeoutRef = useRef<number | null>(null);

    // function หลักในการเชื่อมต่อ 
    const connect = useCallback(() => {
        // ป้องกันการสร้าง Connection ซ้ำซ้อน ถ้ากำลังเชื่อมต่ออยู่
        if(ws.current?.readyState === WebSocket.OPEN || ws.current?.readyState === WebSocket.CONNECTING){
            return;
        }

        const socket = new WebSocket(url);
        ws.current = socket;

        // เมื่อเชื่อมต่อสำเร็จ
        socket.onopen = () => {
            console.log(`Connected to Traffic WebSocket: ${url}`);
            setIsConnected(true);
            setIsReconnecting(false);
            countRef.current = 0; //รีเซ็ตจำนวนครั้งในการลองใหม่
        };

        // เมื่อมีข้อความยิงมาจาก Go Backend
        socket.onmessage = (event: MessageEvent) => {
            try{
                const parsedData: TrafficData = JSON.parse(event.data);
                setData(parsedData);    //บันทึกลง state หลักของ Hook
            }catch(err){
                console.error('Failed to parse incomming traffic data JSON:', err);
            }
        };

        // เมื่อเกิดข้อผิดพลาด 
        socket.onerror = (ErrorEvent) => {
            console.error('WebSocket Error occurred:', ErrorEvent);
        };

        // เมื่อการเชื่อมต่อถูกปิดลง
        socket.onclose = (CloseEvent) => {
            setIsConnected(false);
            ws.current = null;
            console.log(`WebSocket Closed (Code: ${CloseEvent.code})`);

            // Logic การ Auto-Reconnect
            if(countRef.current < reconnectAttempts){
                setIsReconnecting(true);
                countRef.current += 1;
                console.log(`Reconnecting attemp ${countRef.current}/${reconnectAttempts} in ${reconnectInterval} ms...`); 

                reconnectTimeoutRef.current = window.setTimeout(() => {
                    connect();
                }, reconnectInterval); 
            }
            else{
                setIsReconnecting(false);
                console.error('Maximum reconnect attempts reached. Go Backend might be down.'); 
            }
        };
    }, [url, reconnectAttempts, reconnectInterval]);

    // สั่งเรียกใช้งานครั้งแรกเมื่อ Mouse และหั่น Connection ทิ้งเมื่อ unmount
    useEffect(() => {
        connect();

        return () => {
            if(reconnectTimeoutRef.current){
                clearTimeout(reconnectTimeoutRef.current);
            }

            if(ws.current){
                ws.current.close(1000, 'Component unmounted or URL changed');
            }
        };
    }, [connect]);

    // ส่งข้อมูลออกไปให้ UI components
    return { data, isConnected, isReconnecting};
}