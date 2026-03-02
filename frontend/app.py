import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from datetime import datetime

# --- Imports ---
from config import THAI_TZ, init_session_state
from styles import load_css
from services import load_local_db, run_sync_his, run_check_nhso, convert_df_to_excel
from templates import generate_print_html

# --- Setup Page ---
st.set_page_config(page_title="Smart Hospital Sync", layout="wide", page_icon="🏥", initial_sidebar_state="collapsed")
load_css()
init_session_state()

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
        if st.button("เรียกข้อมูล", width='stretch'):
            st.session_state.show_print_preview = False 
            load_local_db(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))

st.markdown("<hr style='margin: 5px 0 20px 0;'>", unsafe_allow_html=True)

d_str = start_date.strftime("%Y-%m-%d")
d_end = end_date.strftime("%Y-%m-%d")

if 'init_load' not in st.session_state:
    st.session_state.init_load = True
    load_local_db(d_str, d_end)

# เตรียม DataFrame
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
    st.button("📥 Sync ข้อมูล HIS", width='stretch', on_click=run_sync_his, args=(d_str, d_end))
    st.button("✅ Sync เลขปิดสิทธิ์ สปสช.", width='stretch', on_click=run_check_nhso, args=(d_str,))
    
    # ---------------------------------------------------------
    # ฟังก์ชัน: ส่งออก Excel
    # ---------------------------------------------------------
    if not df.empty:
        # เตรียมข้อมูลสำหรับ Export ให้เหมือนกับที่แสดงบนหน้าจอ
        export_df = df[['vn', 'hn', 'name', 'vstdate', 'vsttime', 'department', 'pttype', 'pttypename', 'income',  'uc_money', 'paid_money', 'endpoint']].copy()

        def format_time(val):
                if pd.isna(val) or val == "": return "-"
                try:
                    return pd.to_datetime(str(val)).strftime('%H:%M')
                except:
                    return str(val)

        export_df['vsttime'] = export_df['vsttime'].apply(format_time)
        export_df['income'] = export_df['income'].apply(lambda x: f"{x:,.2f}")
        export_df['uc_money'] = export_df['uc_money'].apply(lambda x: f"{x:,.2f}")
        export_df['paid_money'] = export_df['paid_money'].apply(lambda x: f"{x:,.2f}")
        export_df['endpoint'] = export_df['endpoint'].apply(lambda val: f"✅ {val}" if pd.notna(val) and val != "" else "")
        export_df.columns = ['VN', 'HN', 'ชื่อ-สกุล', 'วันรับบริการ', 'เวลารับบริการ', 'แผนก',  'สิทธิ์', 'ชื่อสิทธิ์', 'ค่าใช้จ่าย', 'ลูกหนี้สิทธิ', 'ต้องจ่าย', 'Claim Code']
        
        # สร้างไฟล์ Excel
        excel_data = convert_df_to_excel(export_df)
        
        st.download_button(
            label="📊 ส่งออก Excel",
            data=excel_data,
            file_name=f"Visit_Report_{d_str}_to_{d_end}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width='stretch'
        )
    else:
        # กรณีไม่มีข้อมูล ให้ปุ่มทำงานไม่ได้ (Disabled)
        st.button("📊 ส่งออก Excel", width='stretch', disabled=True)
    # ---------------------------------------------------------
    st.button("🖨️ อยู่ระหว่างพัฒนา", use_container_width=True, disabled=True)
    # with st.expander("🖨️ รายงานไม่ได้ปิดสิทธิ์", expanded=False):
        # if not df.empty:
        #     departments = df['department'].unique().tolist()
        #     selected_deps = st.multiselect("เลือกแผนก", options=departments, default=departments)
        #     if st.button("ดูตัวอย่างก่อนพิมพ์", width='stretch', type="primary", disabled=True):
        #         st.session_state.show_print_preview = True
        #         st.session_state.print_deps = selected_deps
        # else:
        #     st.button("🖨️ รายงานไม่ได้ปิดสิทธิ์ (ไม่มีข้อมูล)", use_container_width=True, disabled=True)

    st.markdown("<p style='font-weight: bold; margin-top: 10px; margin-bottom: 5px;'>System Log:</p>", unsafe_allow_html=True)
    log_content = "<br>".join(st.session_state.logs)
    st.markdown(f"<div class='log-container'>{log_content}</div>", unsafe_allow_html=True)

# ==========================================
# ฝั่งขวา (Main Content OR Print Preview)
# ==========================================
with col_right:
    if st.session_state.show_print_preview:
        st.button("⬅️ ย้อนกลับไปหน้าหลัก", on_click=lambda: st.session_state.update({'show_print_preview': False}))
        st.markdown("---")
        
        df_print = df[df['endpoint'].isna() | (df['endpoint'] == '')].copy()
        if st.session_state.print_deps:
            df_print = df_print[df_print['department'].isin(st.session_state.print_deps)]
        
        if df_print.empty:
            st.info("ไม่พบรายการผู้ป่วยที่ไม่มี Claim Code ในแผนกที่เลือก")
        else:
            html_report = generate_print_html(df_print, d_str, d_end, st.session_state.print_deps)
            components.html(html_report, height=800, scrolling=True)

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
            df_display = df[['vn', 'hn', 'name', 'vstdate', 'vsttime', 'department', 'pttype', 'pttypename', 'income', 'uc_money', 'paid_money', 'endpoint']].copy()
            
            def format_endpoint(val):
                if pd.isna(val) or val == "": return ""
                return f"✅ {val}"
            
            def format_time(val):
                if pd.isna(val) or val == "": return "-"
                try:
                    return pd.to_datetime(str(val)).strftime('%H:%M')
                except:
                    return str(val)
                
            def mask_name(val):
                if not val or pd.isna(val): return "-"
                parts = str(val).split()
                if len(parts) >= 2:
                    first_name = parts[0]
                    last_name = parts[1]
                    masked_first = first_name[:3] + "*" * (len(first_name) - 3) if len(first_name) > 3 else first_name + "*"
                    masked_last = last_name[:3] + "*" * (len(last_name) - 3) if len(last_name) > 3 else last_name + "*"
                    return f"{masked_first} {masked_last}"
                return str(val)[:3] + "***"

            df_display['name'] = df_display['name'].apply(mask_name)

            df_display['vsttime'] = df_display['vsttime'].apply(format_time)
                
            df_display['endpoint'] = df_display['endpoint'].apply(format_endpoint)
            df_display['income'] = df_display['income'].apply(lambda x: f"{x:,.2f}")
            df_display['uc_money'] = df_display['uc_money'].apply(lambda x: f"{x:,.2f}")
            df_display['paid_money'] = df_display['paid_money'].apply(lambda x: f"{x:,.2f}")
            df_display.columns = ['VN', 'HN', 'ชื่อ-สกุล', 'วันรับบริการ', 'เวลารับบริการ', 'แผนก',  'สิทธิ์', 'ชื่อสิทธิ์', 'ค่าใช้จ่าย', 'ลูกหนี้สิทธิ์',  'ชำระเอง', 'Claim Code']
            
            st.dataframe(df_display, width='stretch', hide_index=True, height=550)
        else:
            st.info("ไม่มีข้อมูล กรุณากดปุ่ม 'Sync ข้อมูล HIS' หรือเลือกวันที่ใหม่")