import streamlit as st
import requests
import pandas as pd
import io
from datetime import datetime
from config import API_BASE_URL, THAI_TZ

def add_log(message, color="black"):
    timestamp = datetime.now(THAI_TZ).strftime("%H:%M:%S")
    log_html = f"<span style='color: {color};'>[{timestamp}] {message}</span>"
    st.session_state.logs.insert(0, log_html) 

def load_local_db(d_start, d_end):
    try:
        res = requests.get(f"{API_BASE_URL}/visits", params={"start_date": d_start, "end_date": d_end})
        if res.status_code == 200:
            data = res.json()
            st.session_state.visit_data = data
            add_log(f"✅ ดึงข้อมูลตารางสำเร็จ: {len(data)} รายการ", "green")
        else:
            add_log(f"❌ Load Error: {res.text}", "red")
    except Exception as e:
        add_log(f"❌ Connection Error: {e}", "red")

def run_sync_his(d_start, d_end):
    with st.spinner('📥 กำลังดึงข้อมูลจาก HIS...'):
        try:
            add_log(f"📥 เริ่มดึงข้อมูล HIS ({d_start} ถึง {d_end})...", "#1976D2")
            res = requests.post(f"{API_BASE_URL}/sync/visits", params={"start_date": d_start, "end_date": d_end}, timeout=60)
            if res.status_code == 200:
                add_log(f"✅ ดึงข้อมูล HIS สำเร็จ: {res.json().get('synced_count')} รายการ", "green")
            else:
                add_log(f"❌ Error: {res.text}", "red")
        except Exception as e:
            add_log(f"❌ Connection Fail: {e}", "red")
    load_local_db(d_start, d_end)

def run_check_nhso(d_start):
    with st.spinner('🔍 กำลังตรวจสอบสิทธิ์กับ สปสช...'):
        try:
            add_log(f"🔍 เริ่มตรวจสอบสิทธิ์ NHSO ({d_start})...", "#F57C00")
            res = requests.post(f"{API_BASE_URL}/sync/nhso", params={"check_date": d_start}, timeout=300)
            if res.status_code == 200:
                data = res.json()
                add_log(f"✅ ตรวจสอบครบ: {data.get('total_checked')} คน", "green")
                add_log(f"💾 อัปเดต Claim Code สำเร็จ: {data.get('updated_count')} คน", "green")
            else:
                add_log(f"❌ Error: {res.text}", "red")
        except Exception as e:
            add_log(f"❌ Connection Fail: {e}", "red")
    load_local_db(d_start, d_start)

# ฟังก์ชันสำหรับแปลง DataFrame เป็นไฟล์ Excel
def convert_df_to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
        
        # ปรับขนาดคอลัมน์อัตโนมัติให้สวยงาม
        worksheet = writer.sheets['Sheet1']
        for idx, col in enumerate(df.columns):
            max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
            worksheet.set_column(idx, idx, max_len)
            
    processed_data = output.getvalue()
    return processed_data