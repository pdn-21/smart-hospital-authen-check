import streamlit as st

def load_css():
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
            div[data-testid="column"]:nth-of-type(1) div.stDownloadButton button { background-color: #117A65; color: white; border: none; font-weight: 500;}
            div[data-testid="column"]:nth-of-type(1) div.stButton:nth-of-type(3) button { background-color: #117A65; color: white; border: none; font-weight: 500;} /* สำหรับตอนปุ่มถูก Disable */
            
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