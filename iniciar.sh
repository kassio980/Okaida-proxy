#!/data/data/com.termux/files/usr/bin/bash
cd ~/Okaida-proxy
source .env
echo "🔰 INICIANDO OKAIDA..."
adb kill-server && adb start-server
adb connect $ADB_IP:$ADB_PORTA
redis-server --daemonize yes
go mod tidy
go run ./cmd/proxy &
python3 painel.py
