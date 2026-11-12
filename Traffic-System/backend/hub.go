package main

import (
	"log"
	"net/http"

	"github.com/gorilla/websocket"
)

var upgrader = websocket.Upgrader{
	CheckOrigin: func(r *http.Request) bool {
		return true // จำกัด origin ตอน production
	},
}

func newHub() *Hub {
	return &Hub{
		client: make(map[*websocket.Conn]bool),
	}
}

// broadcast ส่งข้อความ ไปหาทุก client ที่เชื่อม
func (h *Hub) Broadcast(message []byte) {
	h.mu.Lock()
	defer h.mu.Unlock()

	for conn := range h.client {
		if err := conn.WriteMessage(websocket.TextMessage, message); err != nil {
			log.Printf("Write error, removing client: %v\n", err)
			conn.Close()
			delete(h.client, conn)
		}
	}
}
