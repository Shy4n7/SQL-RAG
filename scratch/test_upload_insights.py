import requests, time

auth_url = 'http://localhost:5000/api/v1/auth/login'
print("Logging in...")
login_res = requests.post(auth_url, json={'email': 'admin@profice.edu', 'password': 'admin123'})
token = login_res.json().get('data', {}).get('token')
headers = {'Authorization': f'Bearer {token}'}

session_id = 12
url = f'http://localhost:5000/api/v1/upload/sessions/{session_id}/analysis'

print("Waiting 6 seconds for background AI insights...")
time.sleep(6)

print("Fetching session analysis...")
res = requests.get(url, headers=headers)
print(f"Status: {res.status_code}")
if res.ok:
    data = res.json().get('data', {})
    print(f"Summary: {data.get('summary')}")
    print(f"Actions: {data.get('actions')}")
else:
    print(res.text)
