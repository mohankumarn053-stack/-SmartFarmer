import unittest
import json
from app import app
from database import init_db, get_db_connection

class SmartFarmerTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        with app.app_context():
            init_db()

    def test_pages_render(self):
        pages = ['/', '/login', '/dashboard', '/profile', '/crops', '/weather', '/market', '/disease', '/crop-recommendation', '/updates', '/admin']
        for page in pages:
            res = self.client.get(page)
            self.assertEqual(res.status_code, 200, f"Page {page} failed to render.")

    def test_otp_auth_flow(self):
        # 1. Request OTP
        res = self.client.post('/api/send-otp', json={'phone': '9876543210'})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        otp = data['demo_otp']

        # 2. Verify OTP Login
        res2 = self.client.post('/api/verify-otp-login', json={'phone': '9876543210', 'otp': otp})
        self.assertEqual(res2.status_code, 200)
        data2 = res2.get_json()
        self.assertTrue(data2['success'])

    def test_market_and_best_market_api(self):
        # Market rates list
        res = self.client.get('/api/market-rates?crop=Tomato')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreater(len(data['rates']), 0)

        # Best market calculation
        res2 = self.client.post('/api/best-market', json={
            'crop_name': 'Tomato',
            'quantity_quintals': 25,
            'transport_rate_per_km': 15
        })
        self.assertEqual(res2.status_code, 200)
        data2 = res2.get_json()
        self.assertTrue(data2['success'])
        self.assertIsNotNone(data2['best_market'])

    def test_disease_detection_api(self):
        res = self.client.post('/api/detect-disease', data={'sample_code': 'tomato_early_blight'})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['diagnosis']['disease_name_en'], 'Tomato Early Blight')
        self.assertIn('organic_remedy_en', data['diagnosis'])
        self.assertIn('chemical_remedy_en', data['diagnosis'])

    def test_crop_recommendation_api(self):
        res = self.client.post('/api/recommend-crop', json={
            'nitrogen': 70,
            'phosphorus': 50,
            'potassium': 45,
            'ph': 6.5,
            'temperature': 25,
            'rainfall': 800,
            'soil_type': 'Red Loam'
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreater(len(data['recommendations']), 0)

    def test_multilingual_chatbot_api(self):
        # English
        res_en = self.client.post('/api/chat', json={'message': 'How to control tomato blight?', 'language': 'en'})
        self.assertEqual(res_en.status_code, 200)
        self.assertTrue(len(res_en.get_json()['reply']) > 10)

        # Kannada
        res_kn = self.client.post('/api/chat', json={'message': 'ರೋಗ ನಿಯಂತ್ರಣ ಹೇಗೆ?', 'language': 'kn'})
        self.assertEqual(res_kn.status_code, 200)
        self.assertTrue(len(res_kn.get_json()['reply']) > 10)

        # Hindi
        res_hi = self.client.post('/api/chat', json={'message': 'उर्वरक की मात्रा?', 'language': 'hi'})
        self.assertEqual(res_hi.status_code, 200)
        self.assertTrue(len(res_hi.get_json()['reply']) > 10)

    def test_profile_and_crops_api(self):
        # Update Profile
        res = self.client.post('/api/profile/update', json={
            'name': 'Ramesh Kumar Test',
            'phone': '9876543210',
            'state': 'Karnataka',
            'district': 'Bengaluru Rural',
            'taluk': 'Devanahalli',
            'land_acres': 5.0,
            'soil_type': 'Red Loam',
            'irrigation_type': 'Drip Irrigation',
            'preferred_language': 'kn'
        })
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json()['success'])

        # Add Crop
        res2 = self.client.post('/api/farmer/crops/add', json={
            'crop_name': 'Maize (Corn)',
            'variety': 'Hybrid Yellow',
            'sowing_date': '2026-08-01',
            'land_allocated': 2.0,
            'stage': 'Vegetative'
        })
        self.assertEqual(res2.status_code, 200)
        self.assertTrue(res2.get_json()['success'])

if __name__ == '__main__':
    unittest.main()
