#!/usr/bin/env python3
import os
import subprocess
import sys
import time
from datetime import datetime

HOME_DIR = os.path.expanduser("~")
APP_DIR = os.path.join(HOME_DIR, "deployed_app")

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def deploy_app(branch, commit_hash):
    log("🚀 Starting deployment process")
    log(f"📁 Application directory: {APP_DIR}")
    
    repo_url = "https://github.com/dou1eur/catty-reminders-app.git"
    
    try:
        # 1. Подготовка директории
        log("📁 Preparing application directory...")
        os.makedirs(APP_DIR, exist_ok=True)
        os.chdir(APP_DIR)
        
        # 2. Клонирование или обновление кода
        if not os.path.exists(".git"):
            log("📥 Cloning repository...")
            subprocess.run(["git", "clone", repo_url, "."], check=True)
            log("✅ Repository cloned successfully")
        else:
            log("📥 Updating repository...")
            subprocess.run(["git", "fetch"], check=True)
            
            result = subprocess.run(["git", "branch", "--show-current"], 
                                  capture_output=True, text=True, check=True)
            current_branch = result.stdout.strip()
            log(f"📋 Current branch: {current_branch}")
            
            subprocess.run(["git", "reset", "--hard", f"origin/{current_branch}"], check=True)
            log("✅ Repository updated successfully")
        
        # 3. Устанавливаем ВСЕ зависимости из requirements.txt
        log("📦 Installing ALL dependencies from requirements.txt...")
        result = subprocess.run([
            "pip3", "install", "-r", "requirements.txt", "--break-system-packages"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            log("✅ All dependencies installed successfully")
        else:
            log(f"⚠️  Dependencies installation had issues: {result.stderr}")
        
        # 4. Перезапускаем приложение через systemd (вместо убийства процесса)
        log("🔄 Restarting application via systemd...")
        result = subprocess.run([
            "sudo", "systemctl", "restart", "catty-app"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            log("✅ Application restarted via systemd successfully")
        else:
            log(f"❌ Failed to restart via systemd: {result.stderr}")
            # Fallback: пытаемся запустить напрямую
            log("🔄 Trying direct start...")
            subprocess.run(["pkill", "-f", "uvicorn"], capture_output=True)
            time.sleep(2)
            
            process = subprocess.Popen([
                "python3", "-m", "uvicorn", 
                "app.main:app", 
                "--host", "0.0.0.0", 
                "--port", "8181"
            ], stdout=open("app.log", "w"), stderr=subprocess.STDOUT)
            
            time.sleep(5)
            
            if process.poll() is None:
                log("✅ Application started directly")
            else:
                log("❌ Application failed to start")
        
        # 5. Проверяем статус
        time.sleep(3)
        result = subprocess.run(["sudo", "systemctl", "status", "catty-app"], 
                              capture_output=True, text=True)
        if "active (running)" in result.stdout:
            log("✅ Application is running and healthy")
        else:
            log("⚠️  Application might have issues")
        
        log("🎉 Deployment completed!")
        
    except Exception as e:
        log(f"❌ Deployment failed: {e}")

if __name__ == '__main__':
    branch = sys.argv[1] if len(sys.argv) > 1 else "master"
    commit_hash = sys.argv[2] if len(sys.argv) > 2 else "latest"
    deploy_app(branch, commit_hash)
