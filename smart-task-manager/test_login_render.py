from app import create_app

app = create_app()

with app.test_client() as client:
    response = client.get('/auth/login')
    print("Status:", response.status_code)
    print("Content-Type:", response.content_type)
    print("Content-Length:", len(response.data))
    print("First 300 bytes:", response.data[:300])
