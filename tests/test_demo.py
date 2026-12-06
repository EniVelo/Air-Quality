import unittest
from fastapi.testclient import TestClient
from app.main import app, UI_DIR
from app.aqi import nowcast,pm25_index

class AQITest(unittest.TestCase):
    def test_breakpoints(self):
        for v,a in [(0,0),(9,50),(9.1,51),(35.4,100),(35.5,101),(55.4,150),(55.5,151),(125.4,200),(125.5,201),(225.4,300),(225.5,301),(325.4,500)]:
            self.assertEqual(pm25_index(v)['aqi'],a)
    def test_truncation(self):
        self.assertEqual(pm25_index(35.49)['aqi'],100)
        self.assertEqual(pm25_index(35.9)['aqi'],102)
    def test_invalid(self):
        for v in [-1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError): pm25_index(v)
    def test_nowcast_constant_zero_missing(self):
        self.assertEqual(nowcast([10]*12),10)
        self.assertEqual(nowcast([0]*12),0)
        self.assertIsNone(nowcast([None,None,20]+[20]*9))
        self.assertIsNone(nowcast([20]))
        self.assertEqual(nowcast([None,20,20]),20)
    def test_weight_retains_missing_hour(self):
        self.assertAlmostEqual(nowcast([10,None,2]),(10+2*.5**2)/(1+.5**2))
    def test_above_scale_extrapolated(self):
        self.assertGreater(pm25_index(400)['aqi'],500)

class APITest(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app);self.client.post('/api/demo/reset')
    def test_end_to_end_replay_outage_reset(self):
        first=self.client.get('/api/current').json()
        self.assertEqual(first['cursor'],23)
        self.assertEqual(len(first['stations']),6)
        for _ in range(6): self.client.post('/api/demo/step')
        data=self.client.get('/api/current').json()
        station=next(s for s in data['stations'] if s['station_id']=='TR03')
        self.assertIsNone(station['aqi'])
        self.assertEqual(station['warning_level'],'unknown')
        self.assertFalse(self.client.get('/api/stations/TR03/forecast').json()['available'])
        self.assertGreater(len(self.client.get('/api/warnings').json()['warnings']),0)
        self.assertGreater(self.client.get('/api/metrics').json()['missing_records'],0)
        self.client.post('/api/demo/reset')
        self.assertEqual(self.client.get('/api/current').json()['cursor'],23)
    def test_forecast_stub_no_future_leak(self):
        current=self.client.get('/api/current').json()['stations'][0]
        f=self.client.get('/api/stations/TR01/forecast').json()
        self.assertTrue(f['is_stub'])
        self.assertEqual(len(f['forecasts']),6)
        self.assertTrue(all(r['pm25_ug_m3']==current['pm25_ug_m3'] for r in f['forecasts']))
    def test_routes_and_end(self):
        paths = ['/','/docs','/openapi.json','/api/health','/api/stations/TR01/history']
        if UI_DIR.is_dir():
            paths += ['/static/style.css','/static/app.js']
        for p in paths:
            self.assertEqual(self.client.get(p).status_code,200)
        self.assertEqual(self.client.get('/api/stations/bad/history').status_code,404)
        self.assertEqual(self.client.get('/api/stations/bad/forecast').status_code,404)
        for _ in range(60): self.client.post('/api/demo/step')
        self.assertEqual(self.client.get('/api/current').json()['cursor'],47)
        self.assertEqual(self.client.get('/api/metrics').json()['records_seen'],288)
        self.assertEqual(self.client.get('/api/metrics').json()['missing_records'],4)

if __name__=='__main__': unittest.main(verbosity=2)
