#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import subprocess
import threading
from datetime import datetime

class WebhookHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Простая проверка работы сервера"""
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"GitHub Webhook Server is running!")
    
    def do_POST(self):
        """Обработка вебхуков от GitHub"""
        print(f"\n=== New Webhook Received ===")
        print(f"Time: {datetime.now()}")
        
        try:
            # Читаем данные
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            payload = json.loads(post_data.decode('utf-8'))
            event_type = self.headers.get('X-GitHub-Event', 'unknown')
            
            print(f"Event: {event_type}")
            print(f"Branch: {payload.get('ref', 'unknown')}")
            print(f"Commit: {payload.get('after', 'unknown')}")
            
            # Обрабатываем push события
            if event_type == 'push':
                # Запускаем развертывание в отдельном потоке
                thread = threading.Thread(target=self.run_deployment)
                thread.start()
                print("✅ Deployment started in background")
            
            # Отправляем ответ GitHub
            self.send_success_response()
            
        except Exception as e:
            print(f"❌ Error processing webhook: {e}")
            self.send_error_response()
    
    def run_deployment(self):
        """Запускает процесс развертывания через Bash-скрипт"""
        try:
            print("🚀 Starting deployment with Bash script...")
            result = subprocess.run(
                ["bash", "deploy.sh"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            print("📋 Deployment output:")
            print(result.stdout)
            if result.stderr:
                print("⚠️  Deployment errors:")
                print(result.stderr)
                
            if result.returncode == 0:
                print("✅ Deployment completed successfully!")
            else:
                print(f"❌ Deployment failed with code: {result.returncode}")
                
        except subprocess.TimeoutExpired:
            print("❌ Deployment timeout exceeded")
        except Exception as e:
            print(f"❌ Deployment failed: {e}")
    
    def send_success_response(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {'status': 'ok', 'message': 'Webhook received'}
        self.wfile.write(json.dumps(response).encode())
    
    def send_error_response(self):
        self.send_response(500)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {'status': 'error', 'message': 'Internal server error'}
        self.wfile.write(json.dumps(response).encode())

    def log_message(self, format, *args):
        """Отключаем стандартное логирование запросов"""
        return

def run_webhook_server():
    server = HTTPServer(('0.0.0.0', 8080), WebhookHandler)
    print("🌐 GitHub Webhook server running on 0.0.0.0:8080")
    print("📝 Ready to receive GitHub webhooks...")
    print("💡 Make sure your GitHub webhook URL is: http://webhook.yakovleva.course.prafdin.ru")
    server.serve_forever()

if __name__ == '__main__':
    run_webhook_server()
