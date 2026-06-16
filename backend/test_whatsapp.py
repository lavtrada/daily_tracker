import requests

BASE = 'http://localhost:8000'

r = requests.post(f'{BASE}/api/auth/login', json={'email': 'admin@example.com', 'password': 'admin123'})
token = r.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

print('=== Users with WhatsApp numbers ===')
r = requests.get(f'{BASE}/api/auth/users', headers=headers)
for u in r.json():
    print(f'  {u["username"]}: {u["whatsapp_number"] or "NONE"}')

print('\n=== Testing WhatsApp endpoint ===')
r = requests.get(f'{BASE}/api/whatsapp/test', headers=headers)
print(f'  Test result: {r.json()}')

print('\n=== Triggering pending habits ===')
r = requests.post(f'{BASE}/api/whatsapp/trigger', headers=headers)
print(f'  Trigger result: {r.json()}')
