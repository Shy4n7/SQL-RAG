import requests, time

upload_url = 'http://localhost:5000/api/v1/upload/analyze'
sessions_url = 'http://localhost:5000/api/v1/upload/sessions'

# Login first to get JWT token
auth_url = 'http://localhost:5000/api/v1/auth/login'
print("Logging in...")
login_res = requests.post(auth_url, json={'email': 'admin@profice.edu', 'password': 'admin123'})


if not login_res.ok:
    print("Failed to login", login_res.text)
    exit(1)
token = login_res.json().get('data', {}).get('token')
headers = {'Authorization': f'Bearer {token}'}

# Upload large_synthetic_feedback.csv
print("Uploading large_synthetic_feedback.csv...")
files = {'file': ('large_synthetic_feedback.csv', open('large_synthetic_feedback.csv', 'rb'), 'text/csv')}

t0 = time.time()
upload_res = requests.post(upload_url, headers=headers, files=files)
t1 = time.time()
print(f"Upload Response: {upload_res.status_code} | Time: {round(t1-t0, 3)}s")
if not upload_res.ok:
    print("Upload failed", upload_res.text)
    exit(1)

session_id = upload_res.json().get('data', {}).get('uploadSessionId')
print(f"Created Session ID: {session_id}")

# Poll status until completed
print("Polling session status...")
for i in range(30):
    time.sleep(1)
    status_res = requests.get(sessions_url, headers=headers)
    sessions = status_res.json().get('data', [])
    session_data = next((s for s in sessions if s.get('id') == session_id), None)
    if session_data:
        status = session_data.get('status')
        processed = session_data.get('processedRows')
        total = session_data.get('totalRows')
        print(f"[{i+1}s] Status: {status} | Processed: {processed}/{total}")
        if status == 'completed':
            print("Ingestion completed successfully!")
            break
        elif status == 'failed':
            print("Ingestion failed.")
            break
    else:
        print(f"[{i+1}s] Session not found in list")
