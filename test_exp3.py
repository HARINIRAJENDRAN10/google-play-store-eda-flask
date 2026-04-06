from app import app
import json

with app.test_client() as c:
    print("Testing /exp3 endpoint...")
    r = c.get('/exp3')
    print(f"Status: {r.status_code}")
    
    data = r.get_json()
    if data:
        print(f"Response keys: {list(data.keys())}")
        if 'error' in data:
            print(f"ERROR: {data['error']}")
            print(f"Message: {data['message']}")
        else:
            print(f"merge_stats: {data.get('merge_stats')}")
            print(f"before_sample count: {len(data.get('before_sample', []))}")
            print(f"after_sample count: {len(data.get('after_sample', []))}")
            print("SUCCESS!")
    else:
        print("No data returned!")
