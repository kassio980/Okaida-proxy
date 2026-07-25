FROM golang:1.22-alpine
WORKDIR /app
RUN apk add --no-cache redis python3 py3-pip
COPY go.mod go.sum ./
RUN go mod tidy
COPY . .
RUN pip3 install flask flask-login
EXPOSE 5000 8000 6379
CMD redis-server --daemonize yes && go run ./cmd/proxy & python3 painel.py
