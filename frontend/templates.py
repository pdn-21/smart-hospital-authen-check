import pandas as pd
from datetime import datetime
from config import THAI_TZ

def generate_print_html(df_print, d_start, d_end, selected_deps):
    total_visits = len(df_print)
    total_income = df_print['income'].sum()
    total_uc = df_print['uc_money'].sum()
    total_arrearage = df_print['arrearage'].sum()
    
    deps_str = ", ".join(selected_deps) if selected_deps else "All Departments"
    current_time = datetime.now(THAI_TZ).strftime("%Y-%m-%d %H:%M:%S")

    rows_html = ""
    for i, row in enumerate(df_print.itertuples(), 1):
        vstdate_formatted = pd.to_datetime(row.vstdate).strftime('%d/%m/%Y') if 'vstdate' in df_print.columns else '-'
        rows_html += f"""
        <tr>
            <td>{i}</td><td>{row.vn}</td><td>{row.hn}</td><td>{row.name}</td>
            <td>{vstdate_formatted}</td><td>{row.pttypename}</td><td>{row.department}</td>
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
            @media print {{ .no-print {{ display: none; }} body {{ padding: 0; }} }}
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
            <div class="box"><div class="box-title">Total Visits</div><div class="box-value">{total_visits:,}</div></div>
            <div class="box"><div class="box-title">Total Income</div><div class="box-value">฿{total_income:,.2f}</div></div>
            <div class="box"><div class="box-title">Total UC Money</div><div class="box-value">฿{total_uc:,.2f}</div></div>
            <div class="box"><div class="box-title">Total Arrearage</div><div class="box-value">฿{total_arrearage:,.2f}</div></div>
        </div>
        <table>
            <thead>
                <tr>
                    <th>No.</th><th>VN</th><th>HN</th><th>Name</th><th>Service Date</th><th>pttype</th><th>Department</th>
                    <th class="text-right">Income</th><th class="text-right">UC Money</th><th class="text-right">Arrearage</th>
                </tr>
            </thead>
            <tbody>{rows_html}</tbody>
        </table>
        <div class="footer">
            <div>Printed on: {current_time}<br>Page 1 of 1</div>
            <div class="signature-block">
                <div class="sig-line"></div>
                <strong>AUTHORIZED SIGNATURE</strong><br><span>(Financial Audit Department)</span>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content