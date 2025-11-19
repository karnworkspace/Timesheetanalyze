import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io

# ตั้งค่าหน้าเว็บ
st.set_page_config(page_title="SENA Digital Team Dashboard", layout="wide")

# CSS ตกแต่ง
st.markdown("""
<style>
    .main-header {font-size: 2rem; font-weight: bold; color: #1E40AF;}
</style>
""", unsafe_allow_html=True)

# --- ฟังก์ชันอ่านไฟล์ ---
def load_timesheet_file(file):
    try:
        # อ่านไฟล์ตามประเภท (CSV/Excel)
        if file.name.endswith('.csv'):
            temp_bytes = file.read()
            # อ่าน Header เพื่อหาชื่อพนักงาน
            df_header = pd.read_csv(io.BytesIO(temp_bytes), header=None, nrows=4)
            employee_name = df_header.iloc[2, 2] # Cell C3
            # อ่านข้อมูลจริง
            df = pd.read_csv(io.BytesIO(temp_bytes), header=4)
        else:
            temp_bytes = file.read()
            df_header = pd.read_excel(io.BytesIO(temp_bytes), header=None, nrows=4)
            employee_name = df_header.iloc[2, 2] # Cell C3
            df = pd.read_excel(io.BytesIO(temp_bytes), header=4)
        
        # ถ้าหาชื่อไม่เจอ ให้ใช้ชื่อไฟล์แทน
        if pd.isna(employee_name) or str(employee_name).strip() == "":
            employee_name = file.name.replace('.xlsx', '').replace('.csv', '')
        
        return df, str(employee_name)
    except Exception as e:
        st.error(f"❌ อ่านไฟล์ {file.name} ไม่ได้: {e}")
        return None, None

def clean_data(df, emp_name):
    # เปลี่ยนชื่อคอลัมน์ให้เป็นมาตรฐาน
    col_map = {
        'วันที่\n(Date)': 'Date', 'Task ID': 'TaskID', 'Feature/Module': 'Feature',
        'รายละเอียดงาน\n(Task Description)': 'TaskDesc', 'ชั่วโมง\n(Hours)': 'Hours',
        'สถานะ\n(Status)': 'Status', 'ปัญหา/อุปสรรค\n(Issues)': 'Issues'
    }
    # Rename เฉพาะคอลัมน์ที่มีอยู่จริง
    df = df.rename(columns={k:v for k,v in col_map.items() if k in df.columns})

    # ลบแถวว่างและแถวตัวอย่าง
    if 'TaskID' in df.columns:
        df = df.dropna(subset=['TaskID'])

    # แปลงตัวเลขและวันที่
    if 'Hours' in df.columns:
        df['Hours'] = pd.to_numeric(df['Hours'], errors='coerce').fillna(0)

    # จัดรูปแบบวันที่ให้เป็น DD/MM/YYYY
    if 'Date' in df.columns:
        def format_date(date_val):
            if pd.isna(date_val):
                return ''

            # กรณี 1: ถ้าเป็น datetime object อยู่แล้ว
            if isinstance(date_val, (pd.Timestamp, datetime)):
                return date_val.strftime('%d/%m/%Y')

            # กรณี 2: ถ้าเป็น string
            if isinstance(date_val, str):
                # ถ้ามี slash อยู่แล้ว (เช่น 11/17/2567)
                if '/' in date_val:
                    parts = date_val.split('/')
                    if len(parts) == 3:
                        # สลับเดือนกับวัน (จาก MM/DD/YYYY เป็น DD/MM/YYYY)
                        return f"{parts[1]}/{parts[0]}/{parts[2]}"

                # ถ้ามี dash หรือรูปแบบอื่น ลองแปลงเป็น datetime
                try:
                    dt = pd.to_datetime(date_val, errors='coerce')
                    if pd.notna(dt):
                        return dt.strftime('%d/%m/%Y')
                except:
                    pass

            # กรณี 3: ลองแปลงทุกกรณีที่เหลือ
            try:
                dt = pd.to_datetime(date_val, errors='coerce')
                if pd.notna(dt):
                    return dt.strftime('%d/%m/%Y')
            except:
                pass

            return str(date_val)

        df['Date'] = df['Date'].apply(format_date)

    df['Employee'] = emp_name
    return df

# --- ส่วนแสดงผลหลัก ---
def main():
    st.markdown('<p class="main-header">📊 SENA Digital Team Dashboard</p>', unsafe_allow_html=True)
    st.info("Upload Sheet Timesheet-SENA DIGITAL")

    # กล่องอัปโหลดไฟล์
    uploaded_files = st.file_uploader("📂 อัปโหลด Timesheet", type=['xlsx', 'csv'], accept_multiple_files=True)

    if uploaded_files:
        all_data = []
        for file in uploaded_files:
            df, name = load_timesheet_file(file)
            if df is not None:
                df_clean = clean_data(df, name)
                all_data.append(df_clean)
        
        if all_data:
            # รวมข้อมูลทุกคน
            master_df = pd.concat(all_data, ignore_index=True)

            # แสดง KPI
            total_hours = master_df['Hours'].sum()
            total_tasks = len(master_df)
            issues = master_df[master_df['Issues'].notna() & (master_df['Issues'].astype(str) != '-') & (master_df['Issues'] != '')]
            
            st.markdown("---")
            c1, c2, c3 = st.columns(3)
            c1.metric("⏱️ ชั่วโมงรวมทั้งทีม", f"{total_hours:,.1f} hrs")
            c2.metric("📝 งานทั้งหมด", f"{total_tasks} tasks")
            c3.metric("⚠️ ปัญหาที่พบ", f"{len(issues)} รายการ", delta_color="inverse")

            # แสดงกราฟ
            st.subheader("📈 ภาพรวมการทำงาน")
            tab1, tab2 = st.tabs(["👥 ใครงานหนักสุด (Workload)", "🎯 ทำ Feature ไหนกันบ้าง"])
            
            with tab1:
                # กราฟแท่ง
                fig = px.bar(master_df.groupby('Employee')['Hours'].sum().reset_index(), 
                             x='Employee', y='Hours', color='Employee', text_auto=True)
                st.plotly_chart(fig, use_container_width=True)
            
            with tab2:
                # กราฟวงกลม
                fig = px.pie(master_df, names='Feature', values='Hours', hole=0.4)
                st.plotly_chart(fig, use_container_width=True)

            # ส่วนแสดงปัญหา/อุปสรรค
            if len(issues) > 0:
                st.markdown("---")
                st.subheader("⚠️ ปัญหา/อุปสรรคที่พบ")

                # เตรียมข้อมูลปัญหา
                issues_df = issues[['Employee', 'Date', 'TaskID', 'Feature', 'TaskDesc', 'Issues']].copy()

                # แสดงตามพนักงาน
                for emp in issues_df['Employee'].unique():
                    emp_issues = issues_df[issues_df['Employee'] == emp]
                    with st.expander(f"👤 {emp} - มี {len(emp_issues)} ปัญหา"):
                        st.dataframe(
                            emp_issues[['Date', 'TaskID', 'Feature', 'TaskDesc', 'Issues']],
                            use_container_width=True,
                            hide_index=True
                        )

            # ตารางข้อมูล
            st.markdown("---")
            with st.expander("📋 ดูข้อมูลดิบทั้งหมด (คลิกเพื่อขยาย)"):
                # ฟิลเตอร์ข้อมูล
                col1, col2 = st.columns(2)
                with col1:
                    selected_emp = st.multiselect(
                        "กรองตามพนักงาน:",
                        options=master_df['Employee'].unique(),
                        default=master_df['Employee'].unique()
                    )
                with col2:
                    selected_status = st.multiselect(
                        "กรองตามสถานะ:",
                        options=master_df['Status'].dropna().unique(),
                        default=master_df['Status'].dropna().unique()
                    ) if 'Status' in master_df.columns else []

                # กรองข้อมูล
                filtered_df = master_df[master_df['Employee'].isin(selected_emp)]
                if 'Status' in master_df.columns and selected_status:
                    filtered_df = filtered_df[filtered_df['Status'].isin(selected_status)]

                st.dataframe(filtered_df, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()