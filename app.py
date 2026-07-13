import os
import datetime
import requests
from flask import Flask, request, render_template_string

app = Flask(__name__)

# 模擬資料庫：在記憶體中存放紀錄（Render 免費版重啟時會清空，若需永久儲存可日後串接 MongoDB）
VISIT_LOGS = []

def get_geo_location(ip):
    if ip in ("127.0.0.1", "localhost") or ip.startswith("192.168."):
        return "本地端測試 / 內部網路"
    try:
        # 使用 ip-api.com 的免費繁體中文介面
        response = requests.get(f"http://ip-api.com/json/{ip}?lang=zh-TW", timeout=3)
        data = response.json()
        if data.get("status") == "success":
            country = data.get("country", "")
            region = data.get("regionName", "")  # 縣市名稱
            city = data.get("city", "")
            return f"{country} {region} ({city})"
        return "未知位置"
    except Exception:
        return "位置查詢失敗"

def get_client_ip():
    # 讀取 Render / Cloudflare 轉發的真實 IP
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr

@app.route("/")
def index_page():
    ip = get_client_ip()
    user_agent = request.headers.get("User-Agent", "未知裝置")
    location = get_geo_location(ip)
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    log_entry = {
        "time": current_time,
        "ip": ip,
        "location": location,
        "device": user_agent
    }
    VISIT_LOGS.insert(0, log_entry)

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>歡迎光臨</title>
        <style>
            body { background: #0d1117; color: #e6edf3; font-family: sans-serif; text-align: center; padding-top: 50px; }
            h1 { color: #58a6ff; }
        </style>
    </head>
    <body>
        <h1>網站正在維護中</h1>
        <p>請稍後再試，謝謝您的光臨。</p>
    </body>
    </html>
    """)

@app.route("/admin")
def admin_dashboard():
    admin_template = """
    <!DOCTYPE html>
    <html lang="zh-Hant">
    <head>
        <meta charset="UTF-8">
        <title>系統管理後台 - 訪問日誌</title>
        <style>
            body { background: #161b22; color: #c9d1d9; font-family: -apple-system, sans-serif; padding: 20px; }
            h1 { color: #f0f6fc; border-bottom: 1px solid #30363d; padding-bottom: 10px; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; background: #0d1117; }
            th, td { padding: 12px; text-align: left; border: 1px solid #30363d; font-size: 14px; }
            th { background: #21262d; color: #58a6ff; }
            tr:hover { background: #1f242c; }
            .time { color: #8b949e; }
            .ip { color: #ff7b72; font-family: monospace; font-weight: bold; }
            .loc { color: #7ee787; }
            .dev { color: #a5d6ff; font-size: 12px; }
        </style>
    </head>
    <body>
        <h1>🌐 網站訪問者即時日誌</h1>
        <p>目前總計訪問次數：<strong>{{ logs|length }}</strong> 次</p>
        <table>
            <thead>
                <tr>
                    <th width="15%">訪問時間</th>
                    <th width="15%">IP 地址</th>
                    <th width="20%">地理位置 (縣市)</th>
                    <th width="50%">裝置資訊 (User-Agent)</th>
                </tr>
            </thead>
            <tbody>
                {% for log in logs %}
                <tr>
                    <td class="time">{{ log.time }}</td>
                    <td class="ip">{{ log.ip }}</td>
                    <td class="loc">{{ log.location }}</td>
                    <td class="dev">{{ log.device }}</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="4" style="text-align: center; color: #8b949e;">目前尚無人造訪</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </body>
    </html>
    """
    return render_template_string(admin_template, logs=VISIT_LOGS)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
