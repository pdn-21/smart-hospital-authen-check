from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import models
from database import get_db, get_his_db
from services import internal_sync_visits, internal_sync_nhso, get_thai_today_str, THAI_TZ

router = APIRouter()

@router.get("/")
def read_root():
    return {"message": "API Service is running", "server_time": datetime.now(THAI_TZ).strftime("%Y-%m-%d %H:%M:%S")}

@router.get("/visits")
def get_visits(start_date: str = None, end_date: str = None, db: Session = Depends(get_db)):
    if start_date is None: start_date = get_thai_today_str()
    if end_date is None: end_date = get_thai_today_str()
    visits = db.query(models.VisitList).filter(models.VisitList.vstdate >= start_date, models.VisitList.vstdate <= end_date).order_by(models.VisitList.vstdate.desc(), models.VisitList.vn.asc()).all()
    return visits

@router.post("/sync/visits")
def sync_visits(start_date: str = None, end_date: str = None, db: Session = Depends(get_db), his_db: Session = Depends(get_his_db)):
    if start_date is None: start_date = get_thai_today_str()
    if end_date is None: end_date = get_thai_today_str()
    try:
        count = internal_sync_visits(start_date, end_date, db, his_db)
        return {"status": "success", "synced_count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sync/nhso")
def check_nhso_status(check_date: str = None, db: Session = Depends(get_db)):
    if check_date is None: check_date = get_thai_today_str()
    try:
        total, updated, errors = internal_sync_nhso(check_date, db)
        return {"status": "success", "total_checked": total, "updated_count": updated, "errors": errors[:5]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))