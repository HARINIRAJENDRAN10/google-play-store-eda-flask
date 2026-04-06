from app import app
with app.test_client() as c:
    r = c.get('/exp3')
    print('status', r.status_code)
    d = r.get_json()
    print('keys', list(d.keys()))
    print('review_sample', d.get('review_sample'))
