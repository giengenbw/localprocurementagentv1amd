from fastapi.testclient import TestClient
from app.main import app
def test_health():assert TestClient(app).get('/health').json()['status']=='ok'
def test_chat_cpu():
 r=TestClient(app).post('/api/chat',json={'message':'Material 123456, 10 Stück, 15.12.2026','use_llm':False});assert r.status_code==200 and r.json()['request']['material_number']=='123456'
