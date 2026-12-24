
import urllib.request
import urllib.error

url = "http://127.0.0.1:8000/mcp"

headers = {
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
}

request = urllib.request.Request(
    url,
    headers=headers,
)

try:
    response = urllib.request.urlopen(request)
    print("Status:", response.status)
    print("Response:", response.read().decode()[:500])

except urllib.error.HTTPError as error:
    print("Status:", error.code)
    print("WWW-Authenticate:", error.headers.get("WWW-Authenticate"))
    print("Response:", error.read().decode()[:500])
