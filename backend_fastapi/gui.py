from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse
import os
import dotenv

router = APIRouter()
ENV_FILE = ".env"

@router.get("/db-config", response_class=HTMLResponse)
def get_db_config(success: bool = False):
    dotenv.load_dotenv(ENV_FILE)
    
    # ดึงค่าเดิมมาแสดง ถ้าไม่มีให้โชว์ค่า Default
    db_host = os.getenv("DB_HOST", "127.0.0.1")
    db_port = os.getenv("DB_PORT", "3306")
    db_user = os.getenv("DB_USER", "root")
    db_pass = os.getenv("DB_PASSWORD", "")
    db_name = os.getenv("DB_NAME", "local_db")
    
    his_host = os.getenv("HIS_HOST", "127.0.0.1")
    his_port = os.getenv("HIS_PORT", "3306")
    his_user = os.getenv("HIS_USER", "root")
    his_pass = os.getenv("HIS_PASSWORD", "")
    his_name = os.getenv("HIS_NAME", "his_db")
    
    msg = "<div style='background-color: #d4edda; color: #155724; padding: 12px; border-radius: 5px; margin-bottom: 20px; text-align: center; font-weight: bold;'>✅ บันทึกการตั้งค่าสำเร็จ! (กรุณารีสตาร์ท Backend เพื่อใช้ค่าใหม่)</div>" if success else ""
    
    html = f"""
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
        <title>⚙️ Database Configuration</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #F8FAFC; padding: 30px; }}
            .container {{ max-width: 800px; margin: 0 auto; }}
            h2 {{ color: #1e293b; text-align: center; margin-bottom: 30px; }}
            .grid {{ display: flex; gap: 20px; }}
            .card {{ background: white; padding: 25px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); flex: 1; border: 1px solid #e2e8f0; }}
            h3 {{ margin-top: 0; }}
            label {{ font-size: 14px; color: #475569; font-weight: bold; display: block; margin-top: 15px; }}
            input {{ width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #cbd5e1; border-radius: 4px; box-sizing: border-box; }}
            button {{ background-color: #0284c7; color: white; border: none; padding: 15px 20px; font-size: 16px; border-radius: 6px; cursor: pointer; width: 100%; margin-top: 30px; font-weight: bold; }}
            button:hover {{ background-color: #0369a1; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>⚙️ ตั้งค่าการเชื่อมต่อฐานข้อมูล (Database Config)</h2>
            {msg}
            <form action="/db-config" method="post">
                <div class="grid">
                    <div class="card" style="border-top: 5px solid #3b82f6;">
                        <h3 style="color: #3b82f6;">Local Database (MariaDB)</h3>
                        <label>Host</label> <input type="text" name="db_host" value="{db_host}">
                        <label>Port</label> <input type="text" name="db_port" value="{db_port}">
                        <label>Username</label> <input type="text" name="db_user" value="{db_user}">
                        <label>Password</label> <input type="password" name="db_pass" value="{db_pass}">
                        <label>Database Name</label> <input type="text" name="db_name" value="{db_name}">
                    </div>
                    <div class="card" style="border-top: 5px solid #10b981;">
                        <h3 style="color: #10b981;">HIS Database</h3>
                        <label>Host</label> <input type="text" name="his_host" value="{his_host}">
                        <label>Port</label> <input type="text" name="his_port" value="{his_port}">
                        <label>Username</label> <input type="text" name="his_user" value="{his_user}">
                        <label>Password</label> <input type="password" name="his_pass" value="{his_pass}">
                        <label>Database Name</label> <input type="text" name="his_name" value="{his_name}">
                    </div>
                </div>
                <button type="submit">💾 บันทึกลงไฟล์ .env</button>
            </form>
        </div>
    </body>
    </html>
    """
    return html

@router.post("/db-config", response_class=HTMLResponse)
def save_db_config(
    db_host: str = Form(""), db_port: str = Form(""), db_user: str = Form(""), db_pass: str = Form(""), db_name: str = Form(""),
    his_host: str = Form(""), his_port: str = Form(""), his_user: str = Form(""), his_pass: str = Form(""), his_name: str = Form("")
):
    if not os.path.exists(ENV_FILE): open(ENV_FILE, 'w').close() 
    
    dotenv.set_key(ENV_FILE, "DB_HOST", db_host)
    dotenv.set_key(ENV_FILE, "DB_PORT", db_port)
    dotenv.set_key(ENV_FILE, "DB_USER", db_user)
    dotenv.set_key(ENV_FILE, "DB_PASSWORD", db_pass)
    dotenv.set_key(ENV_FILE, "DB_NAME", db_name)
    
    dotenv.set_key(ENV_FILE, "HIS_HOST", his_host)
    dotenv.set_key(ENV_FILE, "HIS_PORT", his_port)
    dotenv.set_key(ENV_FILE, "HIS_USER", his_user)
    dotenv.set_key(ENV_FILE, "HIS_PASSWORD", his_pass)
    dotenv.set_key(ENV_FILE, "HIS_NAME", his_name)
    
    return get_db_config(success=True)