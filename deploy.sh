#!/bin/bash

echo "🚀 Начинаем развертывание Catty приложения..."

# Создаем директорию для приложения
APP_DIR="/home/yakova/deployed_app"
echo "📁 Создаем директорию для приложения..."
sudo mkdir -p $APP_DIR
sudo chown -R yakova:yakova $APP_DIR

# Копируем/обновляем файлы приложения
echo "📥 Клонируем/обновляем репозиторий..."
cd $APP_DIR

if [ ! -d ".git" ]; then
    git clone https://github.com/dou1eur/catty-reminders-app.git .
else
    git fetch origin
    git reset --hard origin/main
fi

# Устанавливаем зависимости
echo "📦 Устанавливаем зависимости Python..."
pip3 install -r requirements.txt --break-system-packages

# Останавливаем предыдущую версию приложения
echo "🛑 Останавливаем предыдущую версию..."
sudo pkill -f "uvicorn" || true
sleep 2

# Создаем systemd сервис
echo "⚙️  Настраиваем systemd сервис..."
sudo tee /etc/systemd/system/catty-app.service > /dev/null <<EOF
[Unit]
Description=Catty Reminders App
After=network.target

[Service]
Type=simple
User=yakova
WorkingDirectory=$APP_DIR
ExecStart=/usr/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8181
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Перезагружаем systemd и запускаем сервис
echo "🔄 Запускаем systemd сервис..."
sudo systemctl daemon-reload
sudo systemctl enable catty-app
sudo systemctl restart catty-app

# Проверяем статус
echo "🔍 Проверяем статус сервиса..."
if sudo systemctl is-active --quiet catty-app; then
    echo "✅ Catty приложение успешно запущено на порту 8181!"
else
    echo "❌ Ошибка при запуске сервиса"
    sudo systemctl status catty-app --no-pager
    exit 1
fi
