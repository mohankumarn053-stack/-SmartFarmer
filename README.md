# 🌾 SmartFarmer - Intelligent Multilingual Precision Agriculture Platform

A complete, production-ready full-stack agricultural web platform built for Indian farmers, agricultural extension officers, and academic/final-year project demonstrations.

---

## 🚀 Key Features

1. **📱 Farmer Authentication & Session Management**:
   - Phone-number login with fast OTP verification.
   - Profile management: Name, State, District, Land size (acres), Soil classification, and Irrigation type.

2. **🌱 Crops & Seeds Catalog + Field Tracker**:
   - Comprehensive cultivation guides for Indian crops (Paddy, Wheat, Tomato, Cotton, Maize, Potato, Onion, Groundnut, Sugarcane, Ragi, Chilli, etc.).
   - Sowing periods, seed rates, irrigation intervals, fertilizer NPK split timings, and harvest indicators.
   - **Active Crops Tracker**: Log planted crops, receive automated growth stage and next fertilizer reminders.

3. **🌦️ Hyper-Local Weather Advisory**:
   - Real-time weather integration via Open-Meteo API.
   - Tailored agricultural advisories for foliar spraying, rain protection, and irrigation scheduling.
   - 7-day agricultural forecast with rain probability.

4. **💰 APMC Mandi Rates & Best Selling Market Calculator**:
   - Live APMC mandi price comparison across states and districts.
   - **Best Market to Sell Calculator**: Evaluates distance, transport cost, APMC market cess, and calculates the exact net profit to recommend the most lucrative market.

5. **🦠 AI Leaf & Crop Disease Detection**:
   - Drag-and-drop or camera photo upload for diseased crop leaves.
   - One-click sample test leaves for Tomato Early/Late Blight, Potato Early Blight, Rice Blast, Corn Common Rust, and Cotton Leaf Curl.
   - Returns severity, confidence score, symptoms, organic biopesticide remedies, and chemical fungicide controls with dosage.

6. **🌾 Soil & Agro-Climatic Crop Recommendation Advisor**:
   - Input Soil Nitrogen (N), Phosphorus (P), Potassium (K), pH, Temperature, and Rainfall.
   - Ranks top compatible crops with suitability match percentage, yield forecasts, and profit per acre.

7. **🏛️ Government Schemes & Agricultural News**:
   - Direct access to PM-KISAN, PMFBY (Crop Insurance), Kisan Credit Card (KCC), PM-KUSUM (Solar Pumps), and Micro-irrigation subsidies.
   - Emergency pest warnings and weather alerts.

8. **🤖 Multilingual AI Agricultural Assistant (Chatbot)**:
   - Trilingual support: **English**, **ಕನ್ನಡ (Kannada)**, and **हिंदी (Hindi)**.
   - Web Speech API integration for Kannada, Hindi, and English voice input.
   - Instant answers on pest management, NPK fertilizer dosing, weather protection, and government schemes.

9. **👑 Admin Management Portal**:
   - Update APMC market commodity prices.
   - Broadcast emergency farm advisories.

---

## 🛠️ Tech Stack

- **Backend**: Python 3, Flask, SQLite (default zero-config) / MySQL (configurable)
- **Frontend**: Modern Responsive HTML5, CSS3 (Design System with Emerald/Forest Green theme), JavaScript (ES6+), Web Speech API
- **APIs**: Open-Meteo Weather API, AI Agronomy Diagnostic Rules & Heuristic Engine

---

## 🏁 Quick Start & Running Locally

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Application**:
   ```bash
   python app.py
   ```

3. **Open in Browser**:
   ```
   http://127.0.0.1:5000
   ```

4. **Run Automated Tests**:
   ```bash
   python test_backend.py
   ```

---

## 🗄️ Database Configuration (SQLite / MySQL)

By default, SmartFarmer runs on **SQLite** (`smartfarmer.db`) with zero setup and automatically seeds all Indian crops, mandis, leaf diseases, schemes, and alerts.

To switch to **MySQL**:
1. Open `config.py`.
2. Set `USE_MYSQL = True`.
3. Provide your MySQL credentials in `MYSQL_CONFIG` (or set environment variables `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`).

---

## 🌐 Trilingual Support

Use the language switcher located at the top-right of the navigation bar to toggle between:
- 🇬🇧 **English**
- 🇮🇳 **ಕನ್ನಡ (Kannada)**
- 🇮🇳 **हिंदी (Hindi)**
