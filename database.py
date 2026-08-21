import sqlite3
import os
import json
from config import Config

def get_db_connection():
    """Returns a database connection. Default is SQLite with Row factory."""
    conn = sqlite3.connect(Config.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema and seeds initial data."""
    # Ensure upload directory exists
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(os.path.join(Config.BASE_DIR, 'static', 'images', 'leaf-samples'), exist_ok=True)
    os.makedirs(os.path.join(Config.BASE_DIR, 'static', 'images', 'crops'), exist_ok=True)

    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Farmers Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            state TEXT DEFAULT 'Karnataka',
            district TEXT DEFAULT 'Bengaluru Rural',
            taluk TEXT DEFAULT 'Devanahalli',
            land_acres REAL DEFAULT 3.5,
            soil_type TEXT DEFAULT 'Red Loam',
            irrigation_type TEXT DEFAULT 'Drip Irrigation',
            preferred_language TEXT DEFAULT 'en',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 2. Farmer Crops Table (Active Crops Log)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farmer_crops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER NOT NULL,
            crop_name TEXT NOT NULL,
            variety TEXT,
            sowing_date TEXT NOT NULL,
            land_allocated REAL DEFAULT 1.0,
            expected_harvest_date TEXT,
            status TEXT DEFAULT 'Growing',
            stage TEXT DEFAULT 'Vegetative',
            water_reminder_days INTEGER DEFAULT 3,
            fertilizer_next_date TEXT,
            notes TEXT,
            FOREIGN KEY (farmer_id) REFERENCES farmers (id)
        )
    ''')

    # 3. Comprehensive Crop Guides Database
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crop_guides (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name_en TEXT NOT NULL,
            name_kn TEXT NOT NULL,
            name_hi TEXT NOT NULL,
            category TEXT NOT NULL,
            season TEXT NOT NULL,
            soil_types TEXT NOT NULL,
            optimal_temp TEXT NOT NULL,
            optimal_rainfall TEXT NOT NULL,
            seed_rate TEXT NOT NULL,
            sowing_period TEXT NOT NULL,
            duration_days INTEGER NOT NULL,
            water_schedule TEXT NOT NULL,
            fertilizer_guidance TEXT NOT NULL,
            harvest_signs TEXT NOT NULL,
            expected_yield TEXT NOT NULL,
            icon_emoji TEXT DEFAULT '🌱'
        )
    ''')

    # 4. APMC Market Rates Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS market_rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_name TEXT NOT NULL,
            variety TEXT DEFAULT 'Standard',
            state TEXT NOT NULL,
            district TEXT NOT NULL,
            market_name TEXT NOT NULL,
            min_price REAL NOT NULL,
            max_price REAL NOT NULL,
            modal_price REAL NOT NULL,
            unit TEXT DEFAULT '₹ / Quintal',
            trend TEXT DEFAULT 'up',
            distance_km REAL DEFAULT 15.0,
            last_updated TEXT NOT NULL
        )
    ''')

    # 5. Plant Disease Diagnostic Database
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diseases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_name TEXT NOT NULL,
            disease_name_en TEXT NOT NULL,
            disease_name_kn TEXT NOT NULL,
            disease_name_hi TEXT NOT NULL,
            severity TEXT DEFAULT 'Medium',
            symptoms_en TEXT NOT NULL,
            symptoms_kn TEXT NOT NULL,
            symptoms_hi TEXT NOT NULL,
            causes TEXT NOT NULL,
            organic_remedy_en TEXT NOT NULL,
            organic_remedy_kn TEXT NOT NULL,
            organic_remedy_hi TEXT NOT NULL,
            chemical_remedy_en TEXT NOT NULL,
            chemical_remedy_kn TEXT NOT NULL,
            chemical_remedy_hi TEXT NOT NULL,
            prevention_en TEXT NOT NULL,
            prevention_kn TEXT NOT NULL,
            prevention_hi TEXT NOT NULL,
            sample_code TEXT UNIQUE NOT NULL
        )
    ''')

    # 6. Government Schemes & Subsidies
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS government_schemes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title_en TEXT NOT NULL,
            title_kn TEXT NOT NULL,
            title_hi TEXT NOT NULL,
            category TEXT NOT NULL,
            benefits_en TEXT NOT NULL,
            benefits_kn TEXT NOT NULL,
            benefits_hi TEXT NOT NULL,
            eligibility_en TEXT NOT NULL,
            eligibility_kn TEXT NOT NULL,
            eligibility_hi TEXT NOT NULL,
            how_to_apply TEXT NOT NULL,
            official_link TEXT,
            badge TEXT DEFAULT 'Active'
        )
    ''')

    # 7. Agricultural Alerts & News
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farm_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title_en TEXT NOT NULL,
            title_kn TEXT NOT NULL,
            title_hi TEXT NOT NULL,
            severity TEXT NOT NULL,
            message_en TEXT NOT NULL,
            message_kn TEXT NOT NULL,
            message_hi TEXT NOT NULL,
            alert_type TEXT DEFAULT 'Advisory',
            date TEXT NOT NULL
        )
    ''')

    # 8. Disease Scan History
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS disease_scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            image_filename TEXT NOT NULL,
            detected_disease TEXT NOT NULL,
            confidence REAL NOT NULL,
            scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    seed_data_if_empty(cursor, conn)
    conn.close()
    print("Database initialized successfully.")

def seed_data_if_empty(cursor, conn):
    """Seeds rich Indian agricultural datasets if tables are empty."""
    
    # Check if crops already exist
    cursor.execute("SELECT COUNT(*) FROM crop_guides")
    if cursor.fetchone()[0] == 0:
        crop_data = [
            (
                'Tomato', 'ಟೊಮೇಟೊ', 'टमाटर', 'Vegetables', 'Kharif / Rabi / Summer',
                'Well-drained Red Loam, Sandy Loam, Clay Loam (pH 6.0 - 7.0)',
                '20°C - 28°C', '600 - 1200 mm',
                '100 - 150 grams / acre (Hybrid seedlings)',
                'June-July (Kharif), Oct-Nov (Rabi), Jan-Feb (Summer)',
                90,
                'Irrigate immediately after transplanting. Maintain 4-6 days interval in winter, 2-3 days in peak summer. Drip irrigation recommended.',
                'Basal: FYM 10 tons + NPK (50:100:50 kg/acre). Top dressing: Urea 25kg + MOP 25kg at 30 & 60 days after transplanting.',
                'Fruits turn pinkish-red; firm skin texture; harvest early morning or evening.',
                '25 - 35 Tons / Acre',
                '🍅'
            ),
            (
                'Paddy (Rice)', 'ಭತ್ತ (ಅಕ್ಕಿ)', 'धान (चावल)', 'Cereals', 'Kharif / Rabi',
                'Clayey Loam, Alluvial Soil with high water retention (pH 5.5 - 6.5)',
                '22°C - 32°C', '1000 - 1500 mm',
                '20 - 25 kg / acre for transplanted paddy',
                'June - July (Kharif), Nov - Dec (Rabi)',
                120,
                'Maintain 2-5 cm standing water from tillering to grain filling. Drain water 10 days before harvesting.',
                'Basal: NPK 40:20:20 kg/acre + Zinc Sulphate 10 kg. Top dressing: 20 kg Urea at tillering & 20 kg Urea at panicle initiation.',
                '80-85% grains turn golden yellow; moisture content drops to 20-22%.',
                '22 - 28 Quintals / Acre',
                '🌾'
            ),
            (
                'Wheat', 'ಗೋಧಿ', 'गेहूं', 'Cereals', 'Rabi',
                'Well-drained Fertile Loamy, Clay Loam (pH 6.5 - 7.5)',
                '15°C - 25°C', '400 - 650 mm',
                '40 - 50 kg / acre',
                'November 1st - November 25th',
                115,
                'First irrigation at Crown Root Initiation (CRI) 20-25 days. Total 5-6 irrigations during tillering, jointing, flowering, and milk stage.',
                'Basal: NPK 50:25:15 kg/acre. Top dressing: 25 kg Urea after 1st and 2nd irrigation.',
                'Leaves and stems turn dry and yellow; grains harden with <14% moisture.',
                '18 - 24 Quintals / Acre',
                '🌾'
            ),
            (
                'Cotton', 'ಹತ್ತಿ', 'कपास', 'Cash Crops', 'Kharif',
                'Deep Black Cotton Soil (Regur), Deep Alluvial (pH 7.0 - 8.5)',
                '25°C - 35°C', '600 - 1000 mm',
                '1.5 - 2.0 kg Bt Cotton seed / acre',
                'May - June (Pre-monsoon)',
                160,
                'Critical irrigation stages: Square formation, flowering, and boll development. Avoid waterlogging.',
                'Basal: FYM 5 tons + NPK 40:20:20 kg/acre. Top dressing: Nitrogen in 3 splits at 30, 60, and 90 days.',
                'Bolls burst open exposing fluffy white cotton lint; pick in dry weather.',
                '10 - 15 Quintals / Acre',
                '☁️'
            ),
            (
                'Maize (Corn)', 'ಮೆಕ್ಕೆಜೋಳ', 'मक्का', 'Cereals', 'Kharif / Rabi',
                'Well-drained fertile Loamy Soil, Silt Loam (pH 6.0 - 7.5)',
                '21°C - 30°C', '500 - 800 mm',
                '7 - 8 kg / acre (Hybrids)',
                'June - July (Kharif), Oct - Nov (Rabi)',
                100,
                'Irrigate at Knee-high stage, Tasseling stage, Silking, and Grain filling stage.',
                'Basal: NPK 45:25:20 kg/acre + 10kg Zinc. Top dressing: 20 kg Nitrogen at 30 days and 20 kg at flowering.',
                'Outer husk turns brownish-white; kernels are firm with black layer at base.',
                '25 - 32 Quintals / Acre',
                '🌽'
            ),
            (
                'Potato', 'ಆಲೂಗಡ್ಡೆ', 'आलू', 'Vegetables', 'Rabi',
                'Loose, Friable Sandy Loam rich in organic matter (pH 5.2 - 6.4)',
                '15°C - 22°C', '400 - 600 mm',
                '8 - 10 Quintals seed tubers / acre',
                'October 15th - November 10th',
                85,
                'Light and frequent irrigation. Stop irrigation 10 days before harvest to harden skin.',
                'Basal: 10 tons compost + NPK (60:40:40 kg/acre). Top dressing: 30 kg Nitrogen during earthing up at 30 days.',
                'Vines turn yellowish and dry; tubers detach easily from stolons.',
                '80 - 120 Quintals / Acre',
                '🥔'
            ),
            (
                'Onion', 'ಈರುಳ್ಳಿ', 'प्याज', 'Vegetables', 'Kharif / Late Kharif / Rabi',
                'Well-drained Sandy Loam to Clay Loam (pH 6.5 - 7.8)',
                '18°C - 30°C', '500 - 700 mm',
                '4 - 5 kg seed / acre for nursery',
                'July-Aug (Kharif), Oct-Nov (Rabi)',
                110,
                'Frequent light irrigation every 5-7 days. Stop watering 15 days before harvesting.',
                'Basal: FYM 8 tons + NPK 40:20:25 kg/acre + 15 kg Sulphur. Top dressing: 20 kg Urea at 30 and 45 days.',
                '50% neck fall (tops collapse); outer skin dries into characteristic color.',
                '100 - 140 Quintals / Acre',
                '🧅'
            ),
            (
                'Chilli', 'ಮೆಣಸಿನಕಾಯಿ', 'मिर्च', 'Spices / Vegetables', 'Kharif / Rabi',
                'Well-drained Black, Red Loam, Clay Loam (pH 6.0 - 7.5)',
                '20°C - 30°C', '600 - 900 mm',
                '200 - 250 grams / acre',
                'June - July (Kharif), Sept - Oct (Rabi)',
                120,
                'Irrigate every 5-7 days depending on soil moisture. Avoid standing water to prevent root rot.',
                'Basal: FYM 6 tons + NPK 40:30:20 kg/acre. Top dressing: 25 kg Nitrogen at 30, 60, and 90 days.',
                'Green chillies when firm and glossy; Red dry chillies when fully turned deep red.',
                '12 - 18 Quintals (Dry) / Acre',
                '🌶️'
            ),
            (
                'Groundnut', 'ಕಡಲೆಕಾಯಿ', 'मूंगफली', 'Oilseeds', 'Kharif / Summer',
                'Sandy Loam, Red Sandy Loam (pH 6.0 - 7.0)',
                '22°C - 30°C', '500 - 700 mm',
                '40 - 45 kg kernels / acre',
                'June - July (Kharif), Jan - Feb (Summer)',
                105,
                'Critical irrigations: Flowering, Pegging (40-45 days), and Pod development (70-80 days).',
                'Basal: NPK 10:20:20 kg/acre + 150 kg Gypsum at pegging stage for pod filling.',
                'Leaves turn yellow and shed; inner shell develops dark brown netting.',
                '8 - 12 Quintals / Acre',
                '🥜'
            ),
            (
                'Sugarcane', 'ಕಬ್ಬು', 'गन्ना', 'Cash Crops', 'Annual',
                'Deep, well-drained Loamy to Clayey Soils (pH 6.5 - 8.0)',
                '25°C - 38°C', '1200 - 1800 mm',
                '30,000 two-budded setts / acre',
                'Jan - Feb (Ex-seasonal), Oct - Nov (Autumn)',
                330,
                'Requires 25-30 irrigations in furrow/drip. Drip saves 45% water and increases brix sucrose.',
                'Basal: 10 tons compost + NPK 60:30:30 kg/acre. Split nitrogen in 3 top dressings.',
                'Canes turn yellow-tinged, metallic sound on tapping, Brix reading >18%.',
                '40 - 55 Tons / Acre',
                '🎋'
            ),
            (
                'Finger Millet (Ragi)', 'ರಾಗಿ', 'रागी', 'Millets', 'Kharif',
                'Red Loamy, Sandy Loam, Lateritic Soil (pH 5.0 - 7.5)',
                '20°C - 32°C', '500 - 800 mm',
                '4 - 5 kg / acre (Transplanting)',
                'July - August',
                100,
                'Highly drought tolerant. 2-3 protective irrigations during tillering and grain filling.',
                'Basal: FYM 4 tons + NPK 20:15:10 kg/acre. Top dressing: 15 kg Urea at 30 days.',
                'Earheads turn golden brown; seeds harden.',
                '12 - 16 Quintals / Acre',
                '🌾'
            )
        ]
        cursor.executemany('''
            INSERT INTO crop_guides (
                name_en, name_kn, name_hi, category, season, soil_types,
                optimal_temp, optimal_rainfall, seed_rate, sowing_period,
                duration_days, water_schedule, fertilizer_guidance, harvest_signs,
                expected_yield, icon_emoji
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', crop_data)

    # Check if APMC market rates exist
    cursor.execute("SELECT COUNT(*) FROM market_rates")
    if cursor.fetchone()[0] == 0:
        market_data = [
            ('Tomato', 'Hybrid', 'Karnataka', 'Kolar', 'Kolar APMC Market', 1800, 2400, 2200, '₹ / Quintal', 'up', 18.5, '2026-08-21'),
            ('Tomato', 'Desi', 'Karnataka', 'Bengaluru Urban', 'Yeshwanthpur APMC', 1900, 2600, 2350, '₹ / Quintal', 'up', 28.0, '2026-08-21'),
            ('Tomato', 'Hybrid', 'Karnataka', 'Chikkaballapur', 'Chikkaballapur APMC', 1700, 2300, 2050, '₹ / Quintal', 'down', 12.0, '2026-08-21'),
            ('Tomato', 'Hybrid', 'Maharashtra', 'Nashik', 'Pimpalgaon APMC', 1600, 2250, 2000, '₹ / Quintal', 'up', 45.0, '2026-08-21'),
            
            ('Paddy (Rice)', 'Sona Masoori', 'Karnataka', 'Raichur', 'Raichur APMC Market', 2800, 3400, 3150, '₹ / Quintal', 'up', 15.0, '2026-08-21'),
            ('Paddy (Rice)', 'Basmati', 'Punjab', 'Amritsar', 'Amritsar Grain Market', 3600, 4400, 4100, '₹ / Quintal', 'stable', 22.0, '2026-08-21'),
            ('Paddy (Rice)', 'BPT 5204', 'Andhra Pradesh', 'Kurnool', 'Kurnool APMC', 2700, 3300, 3050, '₹ / Quintal', 'up', 30.0, '2026-08-21'),
            ('Paddy (Rice)', 'IR 64', 'Tamil Nadu', 'Thanjavur', 'Thanjavur Regulated Market', 2300, 2750, 2550, '₹ / Quintal', 'stable', 19.0, '2026-08-21'),

            ('Wheat', 'Sharbati', 'Madhya Pradesh', 'Sehore', 'Sehore Mandi', 2600, 3200, 2950, '₹ / Quintal', 'up', 25.0, '2026-08-21'),
            ('Wheat', 'Kalyan Sona', 'Punjab', 'Ludhiana', 'Khanna Grain Market', 2250, 2500, 2400, '₹ / Quintal', 'stable', 14.0, '2026-08-21'),
            ('Wheat', 'Lokwan', 'Maharashtra', 'Pune', 'Pune Gultekdi APMC', 2400, 2900, 2700, '₹ / Quintal', 'up', 32.0, '2026-08-21'),

            ('Onion', 'Red Medium', 'Maharashtra', 'Nashik', 'Lasalgaon APMC (Asia Largest)', 1900, 2700, 2450, '₹ / Quintal', 'up', 40.0, '2026-08-21'),
            ('Onion', 'Garwa', 'Maharashtra', 'Pune', 'Pune Market Yard', 1800, 2500, 2250, '₹ / Quintal', 'stable', 22.0, '2026-08-21'),
            ('Onion', 'Bellary Red', 'Karnataka', 'Hubballi', 'Hubballi APMC', 1750, 2400, 2150, '₹ / Quintal', 'down', 16.0, '2026-08-21'),
            ('Onion', 'Local Red', 'Karnataka', 'Bengaluru Urban', 'Yeshwanthpur APMC', 1850, 2600, 2300, '₹ / Quintal', 'up', 20.0, '2026-08-21'),

            ('Potato', 'Jyoti', 'Uttar Pradesh', 'Agra', 'Agra Mandi', 1100, 1600, 1400, '₹ / Quintal', 'stable', 12.0, '2026-08-21'),
            ('Potato', 'Pukhraj', 'Karnataka', 'Hassan', 'Hassan APMC Market', 1300, 1850, 1650, '₹ / Quintal', 'up', 18.0, '2026-08-21'),
            ('Potato', 'Chandramukhi', 'West Bengal', 'Hooghly', 'Hooghly Mandi', 1200, 1700, 1500, '₹ / Quintal', 'down', 24.0, '2026-08-21'),

            ('Cotton', 'Medium Staple', 'Gujarat', 'Rajkot', 'Rajkot Marketing Yard', 6800, 7600, 7250, '₹ / Quintal', 'up', 15.0, '2026-08-21'),
            ('Cotton', 'Long Staple Bt', 'Maharashtra', 'Akola', 'Akola Cotton Market', 6700, 7500, 7150, '₹ / Quintal', 'up', 28.0, '2026-08-21'),
            ('Cotton', 'DCH-32', 'Karnataka', 'Raichur', 'Raichur APMC', 6900, 7800, 7400, '₹ / Quintal', 'up', 21.0, '2026-08-21'),

            ('Maize (Corn)', 'Yellow Hybrid', 'Karnataka', 'Davanagere', 'Davanagere APMC', 2100, 2450, 2300, '₹ / Quintal', 'up', 10.0, '2026-08-21'),
            ('Chilli', 'Byadgi Stemless', 'Karnataka', 'Haveri', 'Byadgi Chilli APMC', 34000, 46000, 41000, '₹ / Quintal', 'up', 15.0, '2026-08-21'),
            ('Chilli', 'Guntur Teja', 'Andhra Pradesh', 'Guntur', 'Guntur Mirchi Yard', 18000, 24000, 21500, '₹ / Quintal', 'stable', 19.0, '2026-08-21'),
            ('Groundnut', 'TMV-2 Bold', 'Karnataka', 'Tumakuru', 'Tumakuru APMC', 6200, 7100, 6700, '₹ / Quintal', 'up', 14.0, '2026-08-21')
        ]
        cursor.executemany('''
            INSERT INTO market_rates (
                crop_name, variety, state, district, market_name, min_price,
                max_price, modal_price, unit, trend, distance_km, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', market_data)

    # Check if Diseases exist
    cursor.execute("SELECT COUNT(*) FROM diseases")
    if cursor.fetchone()[0] == 0:
        disease_data = [
            (
                'Tomato', 'Tomato Early Blight', 'ಟೊಮೇಟೊ ಆರಂಭಿಕ ಮುಟುರು ರೋಗ', 'टमाटर अगेती झुलसा', 'High',
                'Dark brown to black concentric target-board rings on older lower leaves. Leaves yellow and drop prematurely.',
                'ಹಳೆಯ ಕೆಳಗಿನ ಎಲೆಗಳ ಮೇಲೆ ಕಪ್ಪು ಕಂದು ಬಣ್ಣದ ವೃತ್ತಾಕಾರದ ಕಲೆಗಳು. ಎಲೆಗಳು ಹಳದಿಯಾಗಿ ಉದುರುತ್ತವೆ.',
                'पुरानी निचली पत्तियों पर काले-भूरे रंग के छल्लेदार धब्बे। पत्तियां पीली होकर गिर जाती हैं।',
                'Alternaria solani fungus thriving in high humidity (80%+) and temperatures of 24-29°C.',
                'Spray Neem Seed Kernel Extract (NSKE 5%) or Trichoderma viride @ 5g/L. Remove and destroy infected bottom leaves.',
                'ಬೇವಿನ ಬೀಜದ ಕಷಾಯ (NSKE 5%) ಅಥವಾ ಟ್ರೈಕೋಡರ್ಮಾ ವಿರಿಡೆ 5 ಗ್ರಾಂ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ. ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ.',
                'नीम के बीज का अर्क (NSKE 5%) या ट्राइकोडर्मा विरिडी 5 ग्राम/लीटर का छिड़काव करें। संक्रमित पत्तियों को हटा दें।',
                'Spray Mancozeb 75% WP @ 2.5 g/liter or Chlorothalonil 75% WP @ 2 g/liter at first symptom.',
                'ಮ್ಯಾಂಕೋಜೆಬ್ 75% WP (2.5 ಗ್ರಾಂ/ಲೀಟರ್) ಅಥವಾ ಕ್ಲೋರೋಥಾಲೋನಿಲ್ (2 ಗ್ರಾಂ/ಲೀಟರ್) ಸಿಂಪಡಿಸಿ.',
                'मैनकोजेब 75% WP (2.5 ग्राम/लीटर) या क्लोरोथैलोनिल (2 ग्राम/लीटर) का छिड़काव करें।',
                'Practice 3-year crop rotation; use drip irrigation; avoid overhead watering; space plants properly for ventilation.',
                'ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡಿ; ಹನಿ ನೀರಾವರಿ ಬಳಸಿ; ಮೇಲಿನಿಂದ ನೀರು ಎರಚುವುದನ್ನು ತಪ್ಪಿಸಿ.',
                'फसल चक्र अपनाएं; ड्रिप सिंचाई का प्रयोग करें; पौधों के बीच उचित दूरी रखें।',
                'tomato_early_blight'
            ),
            (
                'Tomato', 'Tomato Late Blight', 'ಟೊಮೇಟೊ ತಡವಾದ ಮುಟುರು ರೋಗ', 'टमाटर पछेती झुलसा', 'Severe',
                'Water-soaked dark greyish-green lesions on leaves and stems. White cottony fungal growth on leaf undersides in morning dew.',
                'ಎಲೆಗಳ ಮೇಲೆ ನೀರಿನಿಂದ ನೆನೆಸಿದ ಕಪ್ಪು-ಬೂದು ಕಲೆಗಳು. ಬೆಳಗಿನ ಇಬ್ಬನಿಯಲ್ಲಿ ಎಲೆಗಳ ಹಿಂಭಾಗದಲ್ಲಿ ಬಿಳಿ ಶಿಲೀಂಧ್ರ ಬೆಳವಣಿಗೆ.',
                'पत्तियों और तनों पर पानी से भीगे गहरे धब्बे। सुबह के समय पत्तियों के नीचे सफेद फफूंद की परत।',
                'Phytophthora infestans oomycete active during cool, wet, humid weather (15-22°C, RH > 90%).',
                'Copper Oxychloride 50% WP @ 3g/L or Bordeaux mixture (1%). Prune dense foliage for sunlight penetration.',
                'ಕಾಪರ್ ಆಕ್ಸಿಕ್ಲೋರೈಡ್ (3 ಗ್ರಾಂ/ಲೀಟರ್) ಅಥವಾ ಬೋರ್ಡೋ ಮಿಶ್ರಣ (1%) ಸಿಂಪಡಿಸಿ.',
                'कॉपर ऑक्सीक्लोराइड (3 ग्राम/लीटर) या बोर्डो मिश्रण (1%) का छिड़काव करें।',
                'Spray Cymoxanil 8% + Mancozeb 64% WP (Curzate) @ 2.5 g/L or Metalaxyl 8% + Mancozeb 64% WP @ 2g/L.',
                'ಮೆಟಲಾಕ್ಸಿಲ್ + ಮ್ಯಾಂಕೋಜೆಬ್ (2 ಗ್ರಾಂ/ಲೀಟರ್) ಅಥವಾ ಸೈಮೋಕ್ಸಾನಿಲ್ + ಮ್ಯಾಂಕೋಜೆಬ್ ಸಿಂಪಡಿಸಿ.',
                'मेटालैक्सिल + मैनकोजेब (2 ग्राम/लीटर) या साइमोक्सानिल + मैनकोजेब का छिड़काव करें।',
                'Use certified disease-free seedlings, destroy wild Solanaceous weeds, ensure furrow drainage.',
                'ಪ್ರಮಾಣೀಕೃತ ಬೀಜ ಬಳಸಿ; ಜಮೀನಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.',
                'प्रमाणित बीजों का उपयोग करें; खेत में जल निकासी की उचित व्यवस्था रखें।',
                'tomato_late_blight'
            ),
            (
                'Potato', 'Potato Early Blight', 'ಆಲೂಗಡ್ಡೆ ಆರಂಭಿಕ ರೋಗ', 'आलू अगेती झुलसा', 'Medium',
                'Small, irregular dark brown spots with concentric rings on lower leaves, leading to leaf blight and defoliation.',
                'ಎಲೆಗಳ ಮೇಲೆ ಕಂದು ಬಣ್ಣದ ವೃತ್ತಾಕಾರದ ಕಲೆಗಳು; ಎಲೆಗಳು ಸುಟ್ಟು ಒಣಗುತ್ತವೆ.',
                'पत्तियों पर गहरे भूरे रंग के छल्लेदार धब्बे, जिससे पत्तियां सूखकर झुलस जाती हैं।',
                'Alternaria solani fungal spores spread by wind and rain splash during warm humid intervals.',
                'Spray Pseudomonas fluorescens @ 10g/L + Vermiwash foliar application. Soil solarization in nursery.',
                'ಸ್ಯೂಡೋಮೊನಾಸ್ ಫ್ಲೋರೊಸೆನ್ಸ್ 10 ಗ್ರಾಂ/ಲೀಟರ್ ಅಥವಾ ಎರೆಹುಳು ದ್ರಾವಣ ಸಿಂಪಡಿಸಿ.',
                'स्यूडोमोनास फ्लोरोसेंस (10 ग्राम/लीटर) या वर्मीवॉश का छिड़काव करें।',
                'Spray Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1 ml/L or Propineb 70% WP @ 2.5 g/L.',
                'ಅಜಾಕ್ಸಿಸ್ಟ್ರೋಬಿನ್ + ಡೈಫೆನೊಕೊನಜೋಲ್ (1 ಮಿ.ಲಿ/ಲೀಟರ್) ಸಿಂಪಡಿಸಿ.',
                'एजोक्सीस्ट्रोबिन + डिफेनोकोनाज़ोल (1 मिली/लीटर) का छिड़काव करें।',
                'Destroy crop residues after harvest, maintain balanced Potassium (K) nutrition to enhance plant immunity.',
                'ಕೊಯ್ಲಿನ ನಂತರ ಹಳೆಯ ಅವಶೇಷ ಸುಟ್ಟುಹಾಕಿ; ಸಮತೋಲಿತ ಪೊಟ್ಯಾಶ್ ಗೊಬ್ಬರ ಒದಗಿಸಿ.',
                'फसल अवशेष नष्ट करें; संतुलित पोटाश खाद देकर पौधों की रोग प्रतिरोधक क्षमता बढ़ाएं।',
                'potato_early_blight'
            ),
            (
                'Paddy (Rice)', 'Rice Blast', 'ಭತ್ತದ ಬೆಂಕಿ ರೋಗ (ಬ್ಲಾಸ್ಟ್)', 'धान का ब्लास्ट रोग', 'Severe',
                'Spindle-shaped elliptical lesions with greyish center and dark reddish-brown margins on leaf blades, nodes, and neck.',
                'ಎಲೆಯ ಮೇಲೆ ದೋಣಿಯಾಕಾರದ ಅಥವಾ ಕಣ್ಣಿನಾಕಾರದ ಬೂದು ಕೇಂದ್ರದ ಕೆಂಪು-ಕಂದು ಕಲೆಗಳು. ಕುತ್ತಿಗೆ ಮುರಿದು ಬೀಳುವುದು.',
                'पत्तियों पर आंख के आकार के धब्बे जिनका केंद्र धूसर और किनारे कत्थई होते हैं। बालियों की गर्दन टूट जाना।',
                'Magnaporthe oryzae fungus favored by excess Nitrogen, high humidity (>90%), and night dew.',
                'Seed treatment with Trichoderma viride @ 10g/kg seed. Spray Cow urine (10%) + Fermented butter milk.',
                'ಬೀಜೋಪಚಾರಕ್ಕೆ ಟ್ರೈಕೋಡರ್ಮಾ 10 ಗ್ರಾಂ/ಕೆಜಿ ಬಳಸಿ; ಹಸುವಿನ ಗಂಜಲ (10%) ಸಿಂಪಡಿಸಿ.',
                'ट्राइकोडर्मा (10 ग्राम/किग्रा) से बीजोपचार करें; गौमूत्र (10%) का छिड़काव करें।',
                'Spray Tricyclazole 75% WP (Beam) @ 0.6 g/L or Isoprothiolane 40% EC @ 1.5 ml/L.',
                'ಟ್ರೈಸೈಕ್ಲಾಜೋಲ್ 75% WP (0.6 ಗ್ರಾಂ/ಲೀಟರ್) ಅಥವಾ ಐಸೊಪ್ರೊಥಿಯೋಲೇನ್ ಸಿಂಪಡಿಸಿ.',
                'ट्राइसाइक्लाज़ोल 75% WP (0.6 ग्राम/लीटर) या इसोप्रोथियोलेन का छिड़काव करें।',
                'Avoid excessive Urea/Nitrogen; split N doses; burn stubble from previously infected plots.',
                'ಹೆಚ್ಚು ಯೂರಿಯಾ ಬಳಸಬೇಡಿ; ಸಮತೋಲಿತ ಸಾರಜನಕ ನೀಡಿ; ಹಿಂದಿನ ಬೆಳೆ ಕಳೆ ಕತ್ತರಿಸಿ.',
                'अधिक यूरिया का उपयोग न करें; नत्रजन को किस्तों में दें; रोग प्रतिरोधी किस्मों की बुवाई करें।',
                'rice_blast'
            ),
            (
                'Corn (Maize)', 'Corn Common Rust', 'ಮೆಕ್ಕೆಜೋಳದ ತುಕ್ಕು ರೋಗ', 'मक्का रतुआ (रस्ट)', 'Medium',
                'Golden-brown to cinnamon-brown pustules scattered across upper and lower leaf surfaces. Powder rubs off on fingers.',
                'ಎಲೆಗಳ ಎರಡೂ ಬದಿಗಳಲ್ಲಿ ಕಂದು ಬಣ್ಣದ ಪುಡಿಯಂತಹ ಗುಳ್ಳೆಗಳು. ಕೈಯಲ್ಲಿ ಮುಟ್ಟಿದರೆ ಪುಡಿ ಅಂಟಿಕೊಳ್ಳುತ್ತದೆ.',
                'पत्तियों के दोनों तरफ दालचीनी जैसे भूरे रंग के उभरे हुए दाने। छूने पर भूरा पाउडर निकलता है।',
                'Puccinia sorghi fungus spread through windborne urediniospores in cool, damp conditions (16-25°C).',
                'Foliar spray of Panchagavya (3%) or Agniastra. Timely removal of wild Sorghum grasses nearby.',
                'ಪಂಚಗವ್ಯ (3%) ಅಥವಾ ಅಗ್ನಿಯಾಸ್ತ್ರ ಸಿಂಪಡಿಸಿ. ಹತ್ತಿರದ ಕಳೆ ಗಿಡಗಳನ್ನು ನಾಶಪಡಿಸಿ.',
                'पंचगव्य (3%) या अग्नियास्त्र का छिड़काव करें। आसपास के खरपतवार नष्ट करें।',
                'Spray Mancozeb 75% WP @ 2.5 g/L or Tebuconazole 25.9% EC @ 1 ml/L at first appearance of pustules.',
                'ಟೆಬುಕೊನಜೋಲ್ (1 ಮಿ.ಲಿ/ಲೀಟರ್) ಅಥವಾ ಮ್ಯಾಂಕೋಜೆಬ್ (2.5 ಗ್ರಾಂ/ಲೀಟರ್) ಸಿಂಪಡಿಸಿ.',
                'टेबुकोनाज़ोल (1 मिली/लीटर) या मैनकोजेब (2.5 ग्राम/लीटर) का छिड़काव करें।',
                'Plant rust-resistant hybrid varieties; plant early in the season to avoid peak spore dispersal.',
                'ರೋಗ ನಿರೋಧಕ ತಳಿಗಳನ್ನು ಬಿತ್ತನೆ ಮಾಡಿ; ಋತುವಿನ ಆರಂಭದಲ್ಲೇ ಬಿತ್ತಿ.',
                'रोग प्रतिरोधी किस्मों का चयन करें और समय पर बुवाई करें।',
                'corn_common_rust'
            ),
            (
                'Cotton', 'Cotton Leaf Curl Virus (CLCuV)', 'ಹತ್ತಿ ಎಲೆ ಮುದುರು ವೈರಸ್ ರೋಗ', 'कपास पत्ती मरोड़ वायरस', 'Severe',
                'Upward and downward leaf curling, thick enation on veins, thickened dark green leaves, stunted boll growth.',
                'ಎಲೆಗಳು ಮೇಲ್ಮುಖವಾಗಿ ಮತ್ತು ಕೆಳಮುಖವಾಗಿ ಮುದುರಿಕೊಳ್ಳುವುದು; ಎಲೆಗಳ ನರಗಳು ದಪ್ಪವಾಗುವುದು.',
                'पत्तियां ऊपर और नीचे की ओर मुड़ जाती हैं; शिराएं मोटी हो जाती हैं और पौधे का विकास रुक जाता है।',
                'Begomovirus transmitted aggressively by Silverleaf Whitefly (Bemisia tabaci).',
                'Install Yellow Sticky Traps @ 15/acre. Spray Neem Oil 10,000 ppm @ 2 ml/L or Verticillium lecanii @ 5g/L.',
                'ಎಕರೆಗೆ 15 ಹಳದಿ ಅಂಟು ಬಲೆಗಳನ್ನು ಅಳವಡಿಸಿ; ಬೇವಿನ ಎಣ್ಣೆ 2 ಮಿ.ಲಿ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ.',
                'प्रति एकड़ 15 पीले चिपचिपे ट्रैप लगाएं; नीम का तेल (2 मिली/लीटर) का छिड़काव करें।',
                'To control whitefly vector: Spray Diafenthiuron 50% WP @ 1.2 g/L or Afidopyropen 50 g/L @ 2 ml/L.',
                'ಬಿಳಿನೊಣ ನಿಯಂತ್ರಣಕ್ಕೆ ಡಯಾಫೆಂಥಿಯುರಾನ್ 50% WP (1.2 ಗ್ರಾಂ/ಲೀಟರ್) ಸಿಂಪಡಿಸಿ.',
                'सफेद मक्खी नियंत्रण हेतु डायफेंथियूरॉन 50% WP (1.2 ग्राम/लीटर) का छिड़काव करें।',
                'Uproot and bury virus-infected plants; maintain field sanitation; control weed hosts like Abutilon.',
                'ವೈರಸ್ ತಗುಲಿದ ಗಿಡಗಳನ್ನು ಕಿತ್ತು ನಾಶಪಡಿಸಿ; ಗದ್ದೆ ಸ್ವಚ್ಛತೆ ಕಾಪಾಡಿ.',
                'संक्रमित पौधों को उखाड़कर नष्ट करें; खेत के आसपास खरपतवार न उगने दें।',
                'cotton_leaf_curl'
            )
        ]
        cursor.executemany('''
            INSERT INTO diseases (
                crop_name, disease_name_en, disease_name_kn, disease_name_hi,
                severity, symptoms_en, symptoms_kn, symptoms_hi, causes,
                organic_remedy_en, organic_remedy_kn, organic_remedy_hi,
                chemical_remedy_en, chemical_remedy_kn, chemical_remedy_hi,
                prevention_en, prevention_kn, prevention_hi, sample_code
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', disease_data)

    # Check if Government Schemes exist
    cursor.execute("SELECT COUNT(*) FROM government_schemes")
    if cursor.fetchone()[0] == 0:
        scheme_data = [
            (
                'Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)',
                'ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN)',
                'प्रधानमंत्री किसान सम्मान निधि (PM-KISAN)',
                'Direct Income Support',
                '₹6,000 per year transferred directly to bank account in 3 equal installments of ₹2,000 every 4 months.',
                'ವರ್ಷಕ್ಕೆ ₹6,000 ನೇರವಾಗಿ ರೈತರ ಖಾತೆಗೆ 3 ಕಂತುಗಳಲ್ಲಿ (ಪ್ರತಿ ಕಂತಿಗೆ ₹2,000) ಜಮೆ.',
                'प्रत्येक 4 महीने में ₹2,000 की 3 समान किस्तों में प्रति वर्ष ₹6,000 सीधे बैंक खाते में।',
                'All landholding farmer families with cultivable land in their name. Valid Aadhaar and land records required.',
                'ತಮ್ಮ ಹೆಸರಿನಲ್ಲಿ ಸಾಗುವಳಿ ಭೂಮಿ ಹೊಂದಿರುವ ಎಲ್ಲಾ ರೈತ ಕುಟುಂಬಗಳು. ಆಧಾರ್ ಮತ್ತು ಪಹಣಿ (RTC) ಕಡ್ಡಾಯ.',
                'अपनी जमीन रखने वाले सभी किसान परिवार। आधार और भूमि रिकॉर्ड आवश्यक।',
                'Apply online via pmkisan.gov.in portal or visit nearest Common Service Center (CSC) with Aadhaar and Land RTC.',
                'https://pmkisan.gov.in',
                'Direct Transfer'
            ),
            (
                'Pradhan Mantri Fasal Bima Yojana (PMFBY)',
                'ಪ್ರಧಾನ ಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ (ಬೆಳೆ ವಿಮೆ)',
                'प्रधानमंत्री फसल बीमा योजना (PMFBY)',
                'Crop Insurance',
                'Comprehensive insurance coverage against crop loss due to non-preventable natural risks (drought, flood, pests). Premium only 1.5% - 2%.',
                'ಬರ, ನೆರೆ, ಕೀಟಬಾಧೆಯಂತಹ ನೈಸರ್ಗಿಕ ವಿಕೋಪಗಳಿಂದ ಉಂಟಾಗುವ ಬೆಳೆ ನಷ್ಟಕ್ಕೆ ಸಂಪೂರ್ಣ ವಿಮಾ ರಕ್ಷಣೆ. ಕಂತು ಕೇವಲ 1.5% - 2%.',
                'प्राकृतिक आपदाओं (सूखा, बाढ़, कीट) से फसल क्षति पर संपूर्ण बीमा सुरक्षा। प्रीमियम केवल 1.5% से 2%।',
                'All farmers growing notified crops in notified areas including sharecroppers and tenant farmers.',
                'ಅಧಿಸೂಚಿತ ಪ್ರದೇಶಗಳಲ್ಲಿ ಅಧಿಸೂಚಿತ ಬೆಳೆ ಬೆಳೆಯುವ ಎಲ್ಲಾ ರೈತರು ಮತ್ತು ಗೇಣಿದಾರರು.',
                'अधिसूचित क्षेत्रों में अधिसूचित फसल उगाने वाले सभी किसान।',
                'Apply through bank branch, PMFBY online portal, or Raitha Samparka Kendra before seasonal cut-off date.',
                'https://pmfby.gov.in',
                'Insurance'
            ),
            (
                'PM Krishi Sinchayee Yojana (Micro-Irrigation Subsidy)',
                'ಪ್ರಧಾನ ಮಂತ್ರಿ ಕೃಷಿ ಸಿಂಚಾಯಿ ಯೋಜನೆ (ಹನಿ ನೀರಾವರಿ ಸಬ್ಸಿಡಿ)',
                'पीएम कृषि सिंचाई योजना (ड्रिप व स्प्रिंकलर सब्सिडी)',
                'Irrigation & Water',
                'Up to 90% subsidy for SC/ST and Small/Marginal farmers (up to 5 acres) on Drip and Sprinkler irrigation systems.',
                'ಸಣ್ಣ ಮತ್ತು ಅತಿ ಸಣ್ಣ ರೈತರಿಗೆ ಹನಿ ನೀರಾವರಿ ಮತ್ತು ತುಂತುರು ನೀರಾವರಿ ಅಳವಡಿಕೆಗೆ 90% ವರೆಗೆ ಸಬ್ಸಿಡಿ.',
                'ड्रिप और स्प्रिंकलर सिंचाई प्रणाली लगाने हेतु छोटे व सीमांत किसानों को 90% तक सब्सिडी।',
                'Farmers having assured water source (borewell/well/canal) and updated land records (RTC).',
                'ಖಚಿತ ನೀರಾವರಿ ಮೂಲ (ಬೋರ್‌ವೆಲ್/ಬಾವಿ) ಮತ್ತು ಪಹಣಿ ಹೊಂದಿರುವ ರೈತರು ಅರ್ಹರು.',
                'निश्चित जल स्रोत (बोरवेल/कुआं) और अद्यतन भूमि रिकॉर्ड वाले किसान।',
                'Submit application at Department of Horticulture / Agriculture or state portal (e.g., K-Kisan / Fruit portal).',
                'https://pmksy.gov.in',
                '90% Subsidy'
            ),
            (
                'Kisan Credit Card (KCC) Scheme',
                'ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC) ಯೋಜನೆ',
                'किसान क्रेडिट कार्ड (KCC) योजना',
                'Farm Credit & Loan',
                'Collateral-free crop loan up to ₹1.60 Lakh and subsidized loans up to ₹3 Lakh at effective 4% interest rate upon prompt repayment.',
                '₹1.60 ಲಕ್ಷದವರೆಗೆ ಯಾವುದೇ ಜಾಮೀನಿಲ್ಲದೆ ಬೆಳೆ ಸಾಲ. ಸಕಾಲಿಕ ಮರುಪಾವತಿ ಮಾಡಿದರೆ ಕೇವಲ 4% ಬಡ್ಡಿ ದರ.',
                '₹1.60 लाख तक बिना गारंटी ऋण और समय पर भुगतान करने पर मात्र 4% ब्याज दर पर ₹3 लाख तक ऋण।',
                'Individual/joint farmers, tenant farmers, self-help groups (SHGs) engaged in agriculture or allied activities.',
                'ಕೃಷಿ ಅಥವಾ ಹೈನುಗಾರಿಕೆಯಲ್ಲಿ ತೊಡಗಿರುವ ರೈತರು, ಸ್ವಸಹಾಯ ಸಂಘಗಳು.',
                'खेती, पशुपालन या मत्स्य पालन करने वाले सभी किसान।',
                'Contact nearest Nationalized/Gramin Bank branch or submit single-page KCC form at local cooperative society.',
                'https://myscheme.gov.in/schemes/kcc',
                'Low Interest 4%'
            ),
            (
                'Soil Health Card Scheme',
                'ಮಣ್ಣು ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಯೋಜನೆ',
                'मृदा स्वास्थ्य कार्ड योजना',
                'Soil & Fertilizer Advisory',
                'Free comprehensive laboratory testing of soil samples (12 parameters: N, P, K, S, Zn, Fe, Cu, Mn, Bo, pH, EC, OC) with tailored crop dosage recommendations.',
                'ರೈತರ ಜಮೀನಿನ ಮಣ್ಣಿನ 12 ಪೋಷಕಾಂಶಗಳ ಉಚಿತ ಪರೀಕ್ಷೆ ಮತ್ತು ರಸಗೊಬ್ಬರ ಶಿಫಾರಸು ಪತ್ರ ವಿತರಣೆ.',
                'मिट्टी के 12 पोषक तत्वों की निःशुल्क लैब जांच और फसलवार संतुलित खाद की सिफारिश।',
                'All farmers across India once every 3 years for each land parcel.',
                'ಎಲ್ಲಾ ಕೃಷಿ ಭೂಮಿ ಹೊಂದಿರುವ ರೈತರು.',
                'भारत के सभी किसान।',
                'Register at local Raitha Samparka Kendra / Krishi Vigyan Kendra (KVK) for soil sample collection.',
                'https://soilhealth.dac.gov.in',
                'Free Testing'
            ),
            (
                'PM-KUSUM (Solar Agriculture Pump Subsidy)',
                'ಪಿಎಂ-ಕುಸುಮ್ (ಸೌರ ಕೃಷಿ ಪಂಪ್ ಯೋಜನೆ)',
                'पीएम-कुसुम (सोलर पंप सब्सिडी योजना)',
                'Solar Energy & Water',
                '60% government subsidy (30% Central + 30% State) + 30% bank loan for installation of standalone Solar Water Pumps (3HP to 10HP).',
                'ಸೌರಶಕ್ತಿ ಕೃಷಿ ಪಂಪ್ ಅಳವಡಿಕೆಗೆ 60% ಸಬ್ಸಿಡಿ (ಕೇಂದ್ರ 30% + ರಾಜ್ಯ 30%) ಮತ್ತು 30% ಬ್ಯಾಂಕ್ ಸಾಲ ಸೌಲಭ್ಯ.',
                'स्टैंडअलोन सोलर वॉटर पंप लगाने के लिए 60% तक सरकारी सब्सिडी (30% केंद्र + 30% राज्य)।',
                'Farmers having agriculture land needing irrigation in non-electrified or daytime electrified zones.',
                'ವಿದ್ಯುತ್ ರಹಿತ ಅಥವಾ ಹಗಲು ವಿದ್ಯುತ್ ಕೊರತೆಯಿರುವ ಪ್ರದೇಶಗಳ ರೈತರು.',
                'सिंचाई के लिए बिजली से वंचित या सोलर पंप लगाने के इच्छुक किसान।',
                'Apply through State Renewable Energy Development Agency (e.g. KREDL in Karnataka / MEDA in Maharashtra).',
                'https://pmkusum.mnre.gov.in',
                '60% Subsidy'
            )
        ]
        cursor.executemany('''
            INSERT INTO government_schemes (
                title_en, title_kn, title_hi, category, benefits_en, benefits_kn,
                benefits_hi, eligibility_en, eligibility_kn, eligibility_hi,
                how_to_apply, official_link, badge
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', scheme_data)

    # Check if Farm Alerts exist
    cursor.execute("SELECT COUNT(*) FROM farm_alerts")
    if cursor.fetchone()[0] == 0:
        alert_data = [
            (
                'Heavy Rainfall & Drainage Advisory',
                'ಭಾರಿ ಮಳೆ ಮತ್ತು ಗದ್ದೆ ನೀರು ಬಸಿದುಹೋಗುವ ಎಚ್ಚರಿಕೆ',
                'भारी बारिश और जल निकासी संबंधी चेतावनी',
                'High',
                'IMD forecasts moderate to heavy thunderstorms over South Interior Karnataka and Western Ghats. Ensure excess rainwater drainage in Tomato and Cotton fields to prevent root rot.',
                'ಮುಂದಿನ 48 ಗಂಟೆಗಳಲ್ಲಿ ಸಾಧಾರಣದಿಂದ ಭಾರಿ ಮಳೆಯಾಗುವ ಸಾಧ್ಯತೆ. ಕೊಳೆ ರೋಗ ತಡೆಗಟ್ಟಲು ಟೊಮೇಟೊ ಮತ್ತು ಹತ್ತಿ ಗದ್ದೆಗಳಲ್ಲಿ ನೀರು ಬಸಿದು ಹೋಗಲು ಕಾಲುವೆ ಮಾಡಿ.',
                'मौसम विभाग के अनुसार अगले 48 घंटों में भारी बारिश की संभावना है। टमाटर और कपास के खेतों में जलभराव रोकने के लिए उचित निकास बनाएं।',
                'Weather',
                '2026-08-21'
            ),
            (
                'Fall Armyworm & Stem Borer Alert in Maize',
                'ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಲದ್ದಿ ಹುಳು (ಆರ್ಮಿವರ್ಮ್) ಬಾಧೆಯ ಎಚ್ಚರಿಕೆ',
                'मक्के में फॉल आर्मीवर्म और तना छेदक कीट की चेतावनी',
                'Urgent',
                'High incidence of Fall Armyworm reported in vegetative maize. Inspect whorls in morning. Install 5 pheromone traps per acre or spray Emamectin Benzoate 5% SG @ 0.4 g/L.',
                'ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಲದ್ದಿ ಹುಳು ಹಾವಳಿ ಕಂಡುಬಂದಿದೆ. ಎಕರೆಗೆ 5 ಮೋಹಕ ಬಲೆ ಅಳವಡಿಸಿ ಅಥವಾ ಎಮಾಮೆಕ್ಟಿನ್ ಬೆಂಜೊಯೇಟ್ (0.4 ಗ್ರಾಂ/ಲೀಟರ್) ಸಿಂಪಡಿಸಿ.',
                'मक्के की फसल में फॉल आर्मीवर्म का प्रकोप देखा गया है। प्रति एकड़ 5 फेरोमोन ट्रैप लगाएं या इमामेक्टिन बेंजोएट (0.4 ग्राम/लीटर) का छिड़काव करें।',
                'Pest Alert',
                '2026-08-20'
            ),
            (
                'Optimal Sowing Window for Rabi Pulses & Gram',
                'ಹಿಂಗಾರು ಬೇಳೆಕಾಳು ಮತ್ತು ಕಡಲೆ ಬಿತ್ತನೆಗೆ ಸೂಕ್ತ ಸಮಯ',
                'रबी दलहन एवं चने की बुवाई का अनुकूल समय',
                'Advisory',
                'Soil moisture is optimal for Bengal Gram (Chana) and Rabi Sunflower sowing. Treat seeds with Rhizobium culture @ 250g/10kg before planting.',
                'ಹಿಂಗಾರು ಕಡಲೆ ಮತ್ತು ಸೂರ್ಯಕಾಂತಿ ಬಿತ್ತನೆಗೆ ಮಣ್ಣಿನ ತೇವಾಂಶ ಹಿತಕರವಾಗಿದೆ. ಬಿತ್ತನೆಗೆ ಮುನ್ನ ರೈಜೋಬಿಯಂ ಜೀವಾಣು ಬೀಜೋಪಚಾರ ಮಾಡಿ.',
                'चने और रबी सूरजमुखी की बुवाई के लिए मिट्टी में उपयुक्त नमी है। बुवाई से पूर्व राइजोबियम से बीजोपचार अवश्य करें।',
                'Sowing Advisory',
                '2026-08-19'
            )
        ]
        cursor.executemany('''
            INSERT INTO farm_alerts (
                title_en, title_kn, title_hi, severity, message_en,
                message_kn, message_hi, alert_type, date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', alert_data)

    # Add a default demo farmer if no farmers exist
    cursor.execute("SELECT COUNT(*) FROM farmers")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO farmers (
                name, phone, password_hash, state, district, taluk, land_acres, soil_type, irrigation_type, preferred_language
            ) VALUES (
                'Ramesh Kumar (ರಮೇಶ್ ಕುಮಾರ್)', '9876543210', 'demo123', 'Karnataka', 'Bengaluru Rural', 'Devanahalli', 4.5, 'Red Loam', 'Drip Irrigation', 'en'
            )
        ''')
        farmer_id = cursor.lastrowid

        # Add initial farmer crops
        cursor.execute('''
            INSERT INTO farmer_crops (
                farmer_id, crop_name, variety, sowing_date, land_allocated, expected_harvest_date, status, stage, water_reminder_days, fertilizer_next_date, notes
            ) VALUES 
            (?, 'Tomato', 'Arka Rakshak (F1 Hybrid)', '2026-07-15', 2.0, '2026-10-15', 'Growing', 'Flowering & Fruit Setting', 2, '2026-08-25', 'Applied basal NPK; drip fertigation on alternate days.'),
            (?, 'Paddy (Rice)', 'Sona Masoori', '2026-06-28', 2.5, '2026-10-28', 'Growing', 'Tillering Stage', 1, '2026-08-28', 'Standing water maintained at 3cm; 1st urea top-dressing done.')
        ''', (farmer_id, farmer_id))

    conn.commit()

if __name__ == '__main__':
    init_db()
