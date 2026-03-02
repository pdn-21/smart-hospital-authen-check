from fastapi import FastAPI
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

# นำเข้าโมดูลของคุณ
from database import engine, SessionLocal, SessionHIS
import models
from services import internal_sync_visits, internal_sync_nhso, get_thai_today_str, THAI_TZ
from api import router as api_router
from gui import router as gui_router  # ดึงหน้าต่างตั้งค่าจาก gui.py

# ดักจับ Error ตอนเปิดแอปครั้งแรก (ถ้ายังไม่มีฐานข้อมูล จะได้เปิดหน้าตั้งค่าขึ้นมาได้)
try:
    models.Base.metadata.create_all(bind=engine)
    print("✅ ตรวจสอบโครงสร้างฐานข้อมูลสำเร็จ")
except Exception as e:
    print(f"⚠️ ไม่สามารถเชื่อมต่อฐานข้อมูลได้ (ระบบจะเปิดให้ตั้งค่าผ่าน GUI): {e}")

def automated_sync_job():
    today_str = get_thai_today_str()
    print(f"\n[{datetime.now(THAI_TZ).strftime('%H:%M:%S')}] ⏳ เริ่มการ Sync อัตโนมัติรอบใหม่...")
    try:
        db = SessionLocal()
        his_db = SessionHIS()
        internal_sync_visits(today_str, today_str, db, his_db)
        total, updated, errors = internal_sync_nhso(today_str, db)
        print(f"✅ Sync สำเร็จ (สปสช. อัปเดต {updated} จาก {total} รายการ)")
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
    finally:
        try:
            db.close()
            his_db.close()
        except:
            pass

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = BackgroundScheduler(timezone=THAI_TZ)
    scheduler.add_job(automated_sync_job, 'interval', hours=2)
    scheduler.start()
    print("⏰ ระบบ Sync อัตโนมัติ (ทุก 2 ชม.) เริ่มทำงานแล้ว")
    yield  
    scheduler.shutdown()
    print("🛑 ปิดระบบ Sync อัตโนมัติ")

# นำทุกอย่างมารวมใน FastAPI ตัวเดียว
app = FastAPI(lifespan=lifespan)

# เพิ่ม API (ของเดิม) เข้าไป โดยใช้ prefix /api เพื่อแยกหมวดหมู่ให้ชัดเจน
app.include_router(api_router, prefix="/api")

# เพิ่มหน้าตั้งค่า GUI เข้าไป
app.include_router(gui_router)

if __name__ == "__main__":
    import uvicorn
    # สั่งรันจากตรงนี้ได้เลย
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)