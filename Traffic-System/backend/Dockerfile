# build engine compile
FROM golang:1.26-alpine As builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
Copy . . 
RUN CGO_ENABLED=0 GOOS=linux go build -o main .

# รันไฟล์โปรแกรมจริง
FROM  alpine:latest
RUN apk --no-cache add ca-certificates
WORKDIR /root/
COPY --from=builder /app/main .
CMD ["./main"]