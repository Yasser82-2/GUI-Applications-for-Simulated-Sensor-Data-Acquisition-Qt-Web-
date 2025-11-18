
# 🖥️ GUI Applications for Simulated Sensor Data Acquisition (Qt & Web)

## 📚 Overview
This repository contains two complementary projects developed as part of my **Embedded Systems Engineering curriculum at INSA Hauts-de-France**.

Both projects focus on **real-time sensor data visualization, alert management, and data handling**, using a **Python-based pseudo sensor** that simulates temperature and humidity values.

---

## 🔹 Project 1 — Desktop GUI (Qt)

### 🎯 Objectives
Design a **desktop graphical interface** allowing real-time visualization and processing of sensor values sent by a Python script.

### 🧩 Features
- Real-time sensor data reading
- Timestamped value display
- Alarm triggering when threshold exceeded
- Local data saving to `.txt` files
- Clear status message & error handling
- Simple and intuitive UI

### 🧰 Technologies
- **Python**
- **PySide6 (Qt)**
- **JSON**
- **Object-Oriented Programming**

---

## 🔹 Project 2 — Web-Based GUI (HTML/JS + Python WebSockets)

### 🎯 Objectives
Develop a **web application** communicating with a Python backend using **WebSockets**, providing real-time and batch data acquisition for monitoring purposes.

### 🧩 Features
- Real-time single acquisition
- Batch acquisition (10 samples / 1-second interval)
- Local storage of timestamped data
- Minimum / Maximum / Average value calculation
- Visual alarm mode on threshold crossing
- Error handling when backend unavailable
- (Optional)
  - °C/°F unit conversion
  - Dynamic chart visualization (e.g. Chart.js)

### 🧰 Technologies
- **Python**
- **Tornado Web Server**
- **WebSockets**
- **HTML / CSS / JavaScript / jQuery**

---

## 🧠 Learning Outcomes
Through these projects, I strengthened my skills in:

- Building **front-end interfaces for embedded systems**
- **Real-time communication** between UI and backend Python module
- **Alarm & error management**
- Handling **sensor data processing**
- Designing **data acquisition workflows**

---

## 🚀 Possible Future Improvements
| Feature | Status |
|---------|---------|
| Replace pseudo sensor with real hardware (Raspberry Pi / ESP32 / STM32) | 🔄 Planned |
| Database storage (SQLite / InfluxDB) | 🟡 Optional |
| Cloud dashboard & MQTT | 🔄 Planned |
| Mobile app version (Flutter / React Native) | 🟡 Optional |
| Dockerized deployment | 🟡 Optional |



