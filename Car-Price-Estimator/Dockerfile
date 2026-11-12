# ใช้ Image ที่มี Go compiler ครบ
FROM golang:1.26-alpine AS builder

WORKDIR /app

COPY go.mod go.sum ./
RUN go mod download

COPY main.go handlers.go models.go ./

RUN CGO_ENABLED=0 GOOS=linux go build -o server .


FROM alpine:latest

WORKDIR /app

RUN apk --no-cache add ca-certificates

COPY  --from=builder /app/server . 

EXPOSE 8080

CMD ["./server"]