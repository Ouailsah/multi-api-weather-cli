import requests

r = requests.post("https://httpbin.org/post", json={"city": "Algiers", "units": "metric"})
print(r.status_code)
print(r.json()["json"])      # what the server received as JSON
print(r.request.headers["Content-Type"])

r = requests.post("https://jsonplaceholder.typicode.com/posts",
                  json={"title": "test", "body": "hello", "userId": 1})
print(r.status_code)         # note this one
print(r.json())