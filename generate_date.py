import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 1. สร้างไฟล์ Timesheet 5 คน
employees = ['น้องเอ (Backend)', 'น้องบี (Frontend)', 'น้องซี (Tester)', 'น้องดี (SA)', 'น้องอี (PM)']
features = ['Login', 'Dashboard', 'Report', 'Payment', 'Setting']

# สร้างไฟล์ Timesheet
for emp in employees:
    data = []
    current_date = datetime(2023, 11, 1)
    for i in range(20): # 20 วันทำงาน
        if current_date.weekday() < 5:
            num_tasks = np.random.randint(1, 3)
            for _ in range(num_tasks):
                row = {
                    'วันที่\n(Date)': current_date.strftime('%d/%m/%Y'),
                    'Task ID': f"T-{np.random.randint(100, 999)}",
                    'Feature/Module': np.random.choice(features),
                    'รายละเอียดงาน\n(Task Description)': 'Test Task',
                    'เวลาเริ่ม\n(Start)': '09:00',
                    'เวลาจบ\n(End)': '18:00',
                    'ชั่วโมง\n(Hours)': np.random.choice([4, 8]),
                    'สถานะ\n(Status)': np.random.choice(['Completed', 'In Progress']),
                    'ปัญหา/อุปสรรค\n(Issues)': np.random.choice(['-', 'Bug', '-'], p=[0.8, 0.1, 0.1])
                }
                data.append(row)
        current_date += timedelta(days=1)
    
    df = pd.DataFrame(data)
    
    # Save เป็น Excel แบบมี Header ว่างๆ ด้านบน 4 บรรทัด (ตาม Template)
    with pd.ExcelWriter(f'Timesheet_{emp.split()[0]}.xlsx', engine='openpyxl') as writer:
        # เขียน Header ปลอม
        dummy = pd.DataFrame([['']*len(df.columns)]*4, columns=df.columns)
        dummy.iloc[2, 2] = emp # ใส่ชื่อพนักงานที่ Cell C3
        dummy.to_excel(writer, index=False, header=False, sheet_name='Sheet1')
        # เขียนข้อมูลจริงเริ่มบรรทัดที่ 5
        df.to_excel(writer, index=False, header=True, startrow=4, sheet_name='Sheet1')

print("✅ สร้างไฟล์ Excel เรียบร้อยแล้ว!")