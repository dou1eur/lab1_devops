#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import subprocess
import os
import threading
from datetime import datetime
import socket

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
            
            # Обрабатываем push события
            if event_type == 'push':
                # Запускаем развертывание в отдельном потоке
                thread = threading.Thread(
                    target=self.deploy_app,
                    args=(payload.get('ref', ''), payload.get('after', ''))
                )
                thread.start()
                print("✅ Deployment started in background")
            
            # Отправляем ответ GitHub
            self.send_success_response()
            
        except Exception as e:
            print(f"❌ Error processing webhook: {e}")
            self.send_error_response()
    
    def deploy_app(self, branch, commit_hash):
        """Запускает процесс развертывания"""
        try:
            print(f"🚀 Starting deployment for commit {commit_hash}")
            result = subprocess.run([
                'python3', 'deploy.py',
                branch, commit_hash
            ], capture_output=True, text=True)
            
            print(f"Deployment output: {result.stdout}")
            if result.stderr:
                print(f"Deployment errors: {result.stderr}")
                
        except Exception as e:
            print(f"Deployment failed: {e}")
    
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
    try:
        server = HTTPServer(('0.0.0.0', 8080), WebhookHandler)
        print("🌐 GitHub Webhook server running on 0.0.0.0:8080")
        print("📝 Ready to receive GitHub webhooks...")
        print("💡 Make sure your GitHub webhook URL is: http://webhook.yakovleva.course.prafdin.ru")
        server.serve_forever()
    except OSError as e:
        print(f"❌ Failed to start webhook server: {e}")
        print("💡 Port 8080 might be already in use. Try:")
        print("   - Kill existing process: pkill -f 'python.*webhook'")
        print("   - Or check: ss -tlnp | grep 8080")

if __name__ == '__main__':
    run_webhook_server()
