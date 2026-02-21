import streamlit as st
import streamlit.components.v1 as components
import requests
import pandas as pd
from datetime import datetime
import pytz

# --- 1. Config & Setup ---
st.set_page_config(page_title="Smart Hospital Sync", layout="wide", page_icon="🏥", initial_sidebar_state="collapsed")
API_BASE_URL = "http://127.0.0.1:8000"
THAI_TZ = pytz.timezone('Asia/Bangkok')

# --- 2. Custom CSS & Font ---
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@300;400;500;600;700&display=swap');
        
        html, body, [class*="css"]  {
            font-family: 'IBM Plex Sans Thai', sans-serif;
        }
        
        header {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        .block-container {padding-top: 1rem; padding-bottom: 1rem; max-width: 95%;}
        
        /* ตกแต่งปุ่ม 4 ปุ่มด้านซ้าย */
        div[data-testid="column"]:nth-of-type(1) div.stButton:nth-of-type(1) button { background-color: #1976D2; color: white; border: none; font-weight: 500;}
        div[data-testid="column"]:nth-of-type(1) div.stButton:nth-of-type(2) button { background-color: #F57C00; color: white; border: none; font-weight: 500;}
        div[data-testid="column"]:nth-of-type(1) div.stButton:nth-of-type(3) button { background-color: #117A65; color: white; border: none; font-weight: 500;}
        
        /* ปุ่มเรียกข้อมูล */
        div[data-testid="column"]:nth-of-type(3) div.stButton button { 
            background-color: #ffffff; 
            color: #34495E; 
            border: 1px solid #D5D8DC; 
            margin-top: 0px; 
            height: 70px; 
            font-size: 20px; 
            font-weight: 500;
            border-radius: 8px; 
        }
        div[data-testid="column"]:nth-of-type(3) div.stButton button:hover {
            border-color: #1976D2;
            color: #1976D2;
        }
        
        .log-container {
            height: 300px; 
            overflow-y: auto; 
            background-color: #F8F9F9; 
            border: 1px solid #D5D8DC; 
            border-radius: 8px; 
            padding: 10px; 
            font-family: 'Consolas', monospace; 
            font-size: 12px;
            line-height: 1.6;
        }
    </style>
""", unsafe_allow_html=True)

# --- 3. State Management ---
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'visit_data' not in st.session_state:
    st.session_state.visit_data = []
if 'show_print_preview' not in st.session_state:
    st.session_state.show_print_preview = False
if 'print_deps' not in st.session_state:
    st.session_state.print_deps = []

def add_log(message, color="black"):
    timestamp = datetime.now(THAI_TZ).strftime("%H:%M:%S")
    log_html = f"<span style='color: {color};'>[{timestamp}] {message}</span>"
    st.session_state.logs.insert(0, log_html) 

# --- 4. Logic Functions ---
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

# HTML สำหรับหน้าพิมพ์เอกสาร
def generate_print_html(df_print, d_start, d_end, selected_deps):
    total_visits = len(df_print)
    total_income = df_print['income'].sum()
    total_uc = df_print['uc_money'].sum()
    total_arrearage = df_print['arrearage'].sum()
    
    deps_str = ", ".join(selected_deps) if selected_deps else "All Departments"
    current_time = datetime.now(THAI_TZ).strftime("%Y-%m-%d %H:%M:%S")

    # สร้างแถวตาราง
    rows_html = ""
    for i, row in enumerate(df_print.itertuples(), 1):
        vstdate_formatted = pd.to_datetime(row.vstdate).strftime('%d/%m/%Y')
        rows_html += f"""
        <tr>
            <td>{i}</td>
            <td>{row.vn}</td>
            <td>{row.hn}</td>
            <td>{row.name}</td>
            <td>{vstdate_formatted}</td>
            <td>{row.pttypename}</td>
            <td>{row.department}</td>
            <td class="text-right">{row.income:,.2f}</td>
            <td class="text-right">{row.uc_money:,.2f}</td>
            <td class="text-right">{row.arrearage:,.2f}</td>
        </tr>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
        <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Sarabun', sans-serif; font-size: 14px; color: #000; padding: 20px; }}
            .no-print {{ text-align: right; margin-bottom: 20px; background: #f8f9fa; padding: 10px; border-radius: 5px; }}
            .print-btn {{ padding: 10px 20px; background: #0b1a26; color: white; border: none; border-radius: 4px; cursor: pointer; font-family: 'Sarabun', sans-serif; font-size: 16px; font-weight: bold; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .header h1 {{ margin: 0; font-size: 24px; font-weight: 700; }}
            .header h3 {{ margin: 5px 0; font-size: 18px; font-weight: 400; }}
            .divider {{ border-top: 3px solid #000; width: 60px; margin: 15px auto; }}
            .info-section {{ display: flex; justify-content: space-between; margin-bottom: 20px; font-size: 14px; border-bottom: 1px solid #ddd; padding-bottom: 10px; }}
            .summary-boxes {{ display: flex; gap: 0; margin-bottom: 20px; border-top: 1px solid #000; border-left: 1px solid #000; }}
            .box {{ flex: 1; border-right: 1px solid #000; border-bottom: 1px solid #000; padding: 15px 5px; text-align: center; }}
            .box-title {{ font-size: 12px; text-transform: uppercase; margin-bottom: 5px; color: #555; }}
            .box-value {{ font-size: 20px; font-weight: bold; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 40px; font-size: 12px; }}
            th, td {{ border-bottom: 1px solid #ddd; padding: 8px 4px; text-align: left; }}
            th {{ border-top: 1px solid #000; border-bottom: 1px solid #000; font-weight: bold; }}
            .text-right {{ text-align: right; }}
            .footer {{ display: flex; justify-content: space-between; margin-top: 50px; font-size: 12px; color: #555; }}
            .signature-block {{ text-align: center; width: 250px; }}
            .sig-line {{ border-bottom: 1px solid #000; margin-bottom: 5px; }}
            @media print {{
                .no-print {{ display: none; }}
                body {{ padding: 0; }}
            }}
        </style>
    </head>
    <body>
        <div class="no-print">
            <span style="float: left; font-size: 18px; font-weight: bold;">🖨️ Print Preview</span>
            <button class="print-btn" onclick="window.print()">Print Document</button>
        </div>

        <div class="header">
            <h1>HOSPITAL INFORMATION SYSTEM</h1>
            <h3>Report: Visits Without Claim Code</h3>
            <div class="divider"></div>
        </div>

        <div class="info-section">
            <div><strong>Date Range:</strong> {pd.to_datetime(d_start).strftime('%d/%m/%Y')} - {pd.to_datetime(d_end).strftime('%d/%m/%Y')}</div>
            <div style="text-align: right; max-width: 50%;"><strong>Department:</strong> {deps_str}</div>
        </div>

        <div class="summary-boxes">
            <div class="box">
                <div class="box-title">Total Visits</div>
                <div class="box-value">{total_visits:,}</div>
            </div>
            <div class="box">
                <div class="box-title">Total Income</div>
                <div class="box-value">฿{total_income:,.2f}</div>
            </div>
            <div class="box">
                <div class="box-title">Total UC Money</div>
                <div class="box-value">฿{total_uc:,.2f}</div>
            </div>
            <div class="box">
                <div class="box-title">Total Arrearage</div>
                <div class="box-value">฿{total_arrearage:,.2f}</div>
            </div>
        </div>

        <table>
            <thead>
                <tr>
                    <th>No.</th>
                    <th>VN</th>
                    <th>HN</th>
                    <th>Name</th>
                    <th>Service Date</th>
                    <th>pttype</th>
                    <th>Department</th>
                    <th class="text-right">Income</th>
                    <th class="text-right">UC Money</th>
                    <th class="text-right">Arrearage</th>
                </tr>
            </thead>
            <tbody>
                {rows_html}
            </tbody>
        </table>

        <div class="footer">
            <div>
                Printed on: {current_time}<br>
                Page 1 of 1
            </div>
            <div class="signature-block">
                <div class="sig-line"></div>
                <strong>AUTHORIZED SIGNATURE</strong><br>
                <span>(Financial Audit Department)</span>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content


# ==========================================
# UI LAYOUT
# ==========================================

top_col1, top_col2 = st.columns([1.5, 1])

with top_col1:
    st.markdown("<h3 style='color: #154360; margin-bottom: 0px;'>ระบบตรวจสอบเลขปิดสิทธิ์อัตโนมัติ</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #7F8C8D; font-size: 14px; margin-top: 0px;'>เชื่อมต่อ HIS และ สปสช.</p>", unsafe_allow_html=True)

with top_col2:
    date_col1, date_col2, btn_col = st.columns([1, 1, 1])
    today = datetime.now(THAI_TZ).date()
    
    with date_col1:
        start_date = st.date_input("From Date", value=today)
    with date_col2:
        end_date = st.date_input("To Date", value=today)
    with btn_col:
        if st.button("เรียกข้อมูล", use_container_width=True):
            st.session_state.show_print_preview = False # ปิดหน้า Preview ถ้ากดเรียกข้อมูลใหม่
            load_local_db(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))

st.markdown("<hr style='margin: 5px 0 20px 0;'>", unsafe_allow_html=True)

d_str = start_date.strftime("%Y-%m-%d")
d_end = end_date.strftime("%Y-%m-%d")
if 'init_load' not in st.session_state:
    st.session_state.init_load = True
    load_local_db(d_str, d_end)

# เตรียม DataFrame หลัก
df = pd.DataFrame(st.session_state.visit_data)
if not df.empty:
    df['income'] = pd.to_numeric(df.get('income', 0), errors='coerce').fillna(0.0)
    df['uc_money'] = pd.to_numeric(df.get('uc_money', 0), errors='coerce').fillna(0.0)
    df['arrearage'] = pd.to_numeric(df.get('arrearage', 0), errors='coerce').fillna(0.0)
    df['department'] = df.get('department', '').fillna('-')

col_left, col_right = st.columns([1.7, 8.3], gap="small")

# ==========================================
# ฝั่งซ้าย (Sidebar Menu)
# ==========================================
with col_left:
    st.button("📥 Sync ข้อมูล HIS", use_container_width=True, on_click=run_sync_his, args=(d_str, d_end))
    st.button("✅ Sync เลขปิดสิทธิ์ สปสช.", use_container_width=True, on_click=run_check_nhso, args=(d_str,))
    st.button("📊 ส่งออก Excel", use_container_width=True)
    
    # เมนู Print แบบมีตัวกรองแผนก
    with st.expander("🖨️ รายงานไม่ได้ปิดสิทธิ์", expanded=False):
        if not df.empty:
            departments = df['department'].unique().tolist()
            selected_deps = st.multiselect("เลือกแผนก", options=departments, default=departments)
            if st.button("ดูตัวอย่างก่อนพิมพ์", use_container_width=True, type="primary"):
                st.session_state.show_print_preview = True
                st.session_state.print_deps = selected_deps
        else:
            st.warning("ไม่มีข้อมูลสำหรับพิมพ์")

        
    st.markdown("<p style='font-weight: bold; margin-top: 10px; margin-bottom: 5px;'>System Log:</p>", unsafe_allow_html=True)
    log_content = "<br>".join(st.session_state.logs)
    st.markdown(f"<div class='log-container'>{log_content}</div>", unsafe_allow_html=True)

# ==========================================
# ฝั่งขวา (Main Content OR Print Preview)
# ==========================================
with col_right:
    # ---------------------------------------------
    # โหมดที่ 1: หน้า Print Preview
    # ---------------------------------------------
    if st.session_state.show_print_preview:
        st.button("⬅️ ย้อนกลับไปหน้าหลัก", on_click=lambda: st.session_state.update({'show_print_preview': False}))
        st.markdown("---")
        
        # กรองข้อมูลคนที่ไม่มี Claim Code และตรงตามแผนกที่เลือก
        df_print = df[df['endpoint'].isna() | (df['endpoint'] == '')].copy()
        if st.session_state.print_deps:
            df_print = df_print[df_print['department'].isin(st.session_state.print_deps)]
        
        if df_print.empty:
            st.info("ไม่พบรายการผู้ป่วยที่ไม่มี Claim Code ในแผนกที่เลือก")
        else:
            html_report = generate_print_html(df_print, d_str, d_end, st.session_state.print_deps)
            components.html(html_report, height=800, scrolling=True)

    # ---------------------------------------------
    # โหมดที่ 2: หน้า Dashboard ปกติ
    # ---------------------------------------------
    else:
        total_visits = len(df)
        with_code = 0
        total_rev = 0.0
        without_code_rev = 0.0

        if not df.empty:
            total_rev = df['uc_money'].sum()
            has_code_mask = df['endpoint'].notna() & (df['endpoint'] != '')
            with_code = has_code_mask.sum()
            without_code_rev = df.loc[~has_code_mask, 'uc_money'].sum()

        without_code = total_visits - with_code

        cards_html = f"""
        <div style="display: flex; gap: 10px; margin-bottom: 20px;">
            <div style="flex: 1; background-color: #21618C; color: white; padding: 15px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="margin: 0; font-size: 32px; font-weight: 600;">{total_visits:,}</h2>
                <p style="margin: 0; font-size: 11px; opacity: 0.9;">Total visit</p>
            </div>
            <div style="flex: 1; background-color: #117A65; color: white; padding: 15px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="margin: 0; font-size: 32px; font-weight: 600;">{with_code:,}</h2>
                <p style="margin: 0; font-size: 11px; opacity: 0.9;">With Claim Code</p>
            </div>
            <div style="flex: 1; background-color: #C0392B; color: white; padding: 15px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="margin: 0; font-size: 32px; font-weight: 600;">{without_code:,}</h2>
                <p style="margin: 0; font-size: 11px; opacity: 0.9;">Without Claim Code</p>
            </div>
            <div style="flex: 1; background-color: #154360; color: white; padding: 15px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="margin: 0; font-size: 32px; font-weight: 600;">฿ {total_rev:,.0f}</h2>
                <p style="margin: 0; font-size: 11px; opacity: 0.9;">Total revenue</p>
            </div>
            <div style="flex: 1; background-color: #900C3F; color: white; padding: 15px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="margin: 0; font-size: 32px; font-weight: 600;">฿ {without_code_rev:,.0f}</h2>
                <p style="margin: 0; font-size: 11px; opacity: 0.9;">Without Claim Code revenue</p>
            </div>
        </div>
        """
        st.markdown(cards_html, unsafe_allow_html=True)
        
        st.markdown("<h4 style='color: #34495E; margin-bottom: 5px;'>Visit List</h4>", unsafe_allow_html=True)

        if not df.empty:
            df_display = df[['vn', 'hn', 'name', 'vstdate', 'pttype', 'pttypename', 'uc_money', 'endpoint']].copy()
            
            def format_endpoint(val):
                if pd.isna(val) or val == "": return ""
                return f"✅ {val}"
                
            df_display['endpoint'] = df_display['endpoint'].apply(format_endpoint)
            df_display['uc_money'] = df_display['uc_money'].apply(lambda x: f"{x:,.2f}")
            df_display.columns = ['VN', 'HN', 'ชื่อ-สกุล', 'วันรับบริการ', 'สิทธิ์', 'ชื่อสิทธิ์', 'ค่าใช้จ่าย', 'Claim Code']
            
            st.dataframe(df_display, use_container_width=True, hide_index=True, height=550)
        else:
            st.info("ไม่มีข้อมูล กรุณากดปุ่ม 'Sync ข้อมูล HIS' หรือเลือกวันที่ใหม่")