# 🚀 คู่มือการ Deploy SENA Timesheet Dashboard บน Docker Server

## 📋 ข้อมูล Server
- **IP Address:** 172.22.22.11
- **SSH User:** admindigital
- **คำสั่ง SSH:** `ssh admindigital@172.22.22.11`

---

## 🛠️ ขั้นตอนการ Deploy

### 1. เตรียมไฟล์บนเครื่องของคุณ

ตรวจสอบว่ามีไฟล์ทั้งหมดในโฟลเดอร์:
```
Timesheet_dashboard/
├── dashboard.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── how-to-use.md
└── DEPLOYMENT.md (ไฟล์นี้)
```

### 2. อัปโหลดไฟล์ไปยัง Server

**วิธีที่ 1: ใช้ SCP (แนะนำ)**

เปิด Terminal บนเครื่องของคุณแล้วรันคำสั่ง:

```bash
# เข้าไปที่โฟลเดอร์หลัก
cd /Users/nk-lamy/Desktop/Coding/

# สร้างโฟลเดอร์บน server (ถ้ายังไม่มี)
ssh admindigital@172.22.22.11 "mkdir -p ~/apps/timesheet-dashboard"

# Copy ไฟล์ทั้งหมดไปยัง server
scp -r Timesheet_dashboard/* admindigital@172.22.22.11:~/apps/timesheet-dashboard/
```

**วิธีที่ 2: ใช้ rsync (เร็วกว่า)**

```bash
rsync -avz --progress Timesheet_dashboard/ admindigital@172.22.22.11:~/apps/timesheet-dashboard/
```

### 3. SSH เข้าสู่ Server

```bash
ssh admindigital@172.22.22.11
```

### 4. ไปยังโฟลเดอร์แอปพลิเคชัน

```bash
cd ~/apps/timesheet-dashboard
```

### 5. Build และรัน Docker Container

```bash
# Build Docker image
docker-compose build

# รัน container
docker-compose up -d
```

### 6. ตรวจสอบสถานะ

```bash
# ดูสถานะ container
docker-compose ps

# ดู logs
docker-compose logs -f timesheet-dashboard
```

---

## 🌐 การเข้าถึง Dashboard

หลังจาก deploy เรียบร้อย สามารถเข้าถึงได้ที่:

- **จากภายในเครือข่าย:** http://172.22.22.11:8501
- **จากเครื่องอื่นๆ ในเครือข่าย SENA:** http://172.22.22.11:8501

---

## 🔄 คำสั่งที่ใช้บ่อย

### ดูสถานะ Container
```bash
docker-compose ps
```

### ดู Logs แบบ Real-time
```bash
docker-compose logs -f
```

### หยุด Container
```bash
docker-compose stop
```

### เริ่ม Container อีกครั้ง
```bash
docker-compose start
```

### Restart Container
```bash
docker-compose restart
```

### ลบ Container (ข้อมูลจะหาย!)
```bash
docker-compose down
```

### อัปเดตโค้ดและ Rebuild
```bash
# หยุด container เก่า
docker-compose down

# Pull โค้ดใหม่ (หรือ copy ไฟล์ใหม่)
# ...

# Build และรันใหม่
docker-compose build --no-cache
docker-compose up -d
```

---

## 🔧 การแก้ไขไฟล์และอัปเดต

### วิธีที่ 1: แก้ไขบนเครื่องแล้ว Upload ใหม่

```bash
# บนเครื่องของคุณ
cd /Users/nk-lamy/Desktop/Coding/
scp Timesheet_dashboard/dashboard.py admindigital@172.22.22.11:~/apps/timesheet-dashboard/

# บน server
ssh admindigital@172.22.22.11
cd ~/apps/timesheet-dashboard
docker-compose restart
```

### วิธีที่ 2: แก้ไขบน Server โดยตรง

```bash
# SSH เข้าไป
ssh admindigital@172.22.22.11
cd ~/apps/timesheet-dashboard

# แก้ไขด้วย nano หรือ vi
nano dashboard.py

# Restart
docker-compose restart
```

---

## 📊 การเปลี่ยน Port (ถ้าต้องการ)

หากต้องการเปลี่ยน port จาก 8501 เป็น port อื่น:

1. แก้ไขไฟล์ `docker-compose.yml`:
```yaml
ports:
  - "8080:8501"  # เปลี่ยนจาก 8501:8501 เป็น 8080:8501
```

2. Restart:
```bash
docker-compose down
docker-compose up -d
```

3. เข้าถึงที่: http://172.22.22.11:8080

---

## 🛡️ Security & Best Practices

### 1. ตั้งค่า Reverse Proxy (แนะนำ)

หากต้องการให้เข้าถึงผ่าน domain name หรือเพิ่ม HTTPS:

```bash
# ติดตั้ง Nginx หรือใช้ Nginx ที่มีอยู่แล้ว
# สร้าง config ใหม่
sudo nano /etc/nginx/sites-available/timesheet

# เพิ่ม config:
server {
    listen 80;
    server_name timesheet.sena.local;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/timesheet /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 2. ตั้งค่า Auto-restart

Docker compose ตั้งค่า `restart: unless-stopped` ไว้แล้ว container จะ restart อัตโนมัติถ้า server รีบูท

---

## 🐛 การแก้ปัญหา

### ปัญหา: Container ไม่ขึ้น

```bash
# ดู logs
docker-compose logs

# ตรวจสอบว่า port ถูกใช้งานอยู่หรือไม่
sudo netstat -tulpn | grep 8501

# ถ้า port ถูกใช้งาน เปลี่ยน port ใน docker-compose.yml
```

### ปัญหา: Permission Denied

```bash
# เพิ่ม user เข้า docker group
sudo usermod -aG docker admindigital

# Logout และ Login ใหม่
```

### ปัญหา: Out of Memory

```bash
# เพิ่ม memory limit ใน docker-compose.yml
services:
  timesheet-dashboard:
    # ...
    mem_limit: 1g
    memswap_limit: 1g
```

---

## 📞 ติดต่อ

หากมีปัญหาหรือข้อสงสัย กรุณาติดต่อทีม Digital

---

## ✅ Checklist ก่อน Deploy

- [ ] ตรวจสอบว่าไฟล์ทั้งหมดครบถ้วน
- [ ] ทดสอบบนเครื่อง local แล้ว (localhost:8501)
- [ ] SSH เข้า server ได้
- [ ] Docker และ Docker Compose ติดตั้งบน server แล้ว
- [ ] Port 8501 ว่าง (หรือเลือก port อื่น)
- [ ] Backup ข้อมูลเก่า (ถ้ามี)

---

**เรียบร้อย! Dashboard พร้อมใช้งานแล้ว 🎉**
