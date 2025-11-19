# ใช้ Python 3.11 slim image
FROM python:3.11-slim

# ตั้งค่า working directory
WORKDIR /app

# Copy requirements และติดตั้ง dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy ไฟล์ทั้งหมดเข้า container
COPY . .

# Expose port 8501 (Streamlit default port)
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# รัน Streamlit
CMD ["streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
