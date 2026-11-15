# Episode 7: What is an API? Call real APIs, fake a "Sign in with Google", build your own API, then spam it

Every command from the video, in order. You need Python 3.9+ and `curl` (macOS and Linux have it; on Windows use `curl.exe`
in PowerShell, because plain `curl` there is a different command). Only `weather.py` and `customer.py` need one extra package:
```
pip install requests
```
The public APIs used here (Open-Meteo, GitHub) are free and need no sign-up and no key. `google.py` and `kitchen.py` are tiny
servers that only listen on `127.0.0.1` (this computer), so nobody else can reach them.

The only API key in this folder, `demo-key-123`, is FAKE. Never put a real key in code you share.

---

## 1. What is an API? Call a weather API with no app at all
```
curl "https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=43.65&longitude=-79.38"
curl "https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=19.07&longitude=72.88"
```
- `/v1/forecast` is the endpoint (the dish). Everything after `?` is the order: what you want, and where.
- 43.65, -79.38 is downtown Toronto; 19.07, 72.88 is Mumbai. Try your own city's latitude and longitude.
- The answer is JSON: no page, just data. `temperature_2m` = the temperature 2 metres above the ground.

## 2. "Sign in with Google": who's the waiter? (a PRETEND Google)
```
python3 google.py &
curl localhost:9000/me
TOKEN=$(curl -s -d password=hunter2 localhost:9000/login)
echo $TOKEN
curl -H "Authorization: Bearer $TOKEN" localhost:9000/me
kill %1
```
- `&` runs the pretend Google in the background. `/me` = "who is this user?". Without a token: `no valid token`.
- `/login` is the "Google page": only it ever sees the password. It answers with a token (a ticket), kept in `$TOKEN`.
- With the ticket, the app gets name and email. Never the password. Real Google does this with OAuth, plus much more security.

## 3. Where else are APIs hiding? A weather app = two APIs glued together
```
cat weather.py
python3 weather.py Toronto
python3 weather.py Mumbai
python3 weather.py 'Mexico City'
```
The geocoding API turns a city name into a latitude and longitude, and the forecast API turns those into the weather.
One API's answer becomes the next API's order. (Toronto reads a little different from step 1, because the geocoder's
Toronto point is a few km away from downtown.)

## 4. What comes back? JSON, a status code, and how fast
```
curl -s "https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=43.65&longitude=-79.38" | python3 -m json.tool
curl -s -o /dev/null -w '%{http_code} in %{time_total} s\n' "https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=43.65&longitude=-79.38"
curl -s https://api.github.com/users/octocat | grep -E '"(name|public_repos|followers)"'
curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/users/nobody-here-glue-xyz
```
- `| python3 -m json.tool` makes JSON readable. `-o /dev/null` throws the answer away, `-w` prints only what you ask for.
- `200` = OK, `404` = not found. The code says what happened before your program reads the answer.

## 5. API keys: our own kitchen
```
python3 kitchen.py & sleep 1
curl -i localhost:8000/v1/menu
curl -i -H 'X-API-Key: demo-key-123' localhost:8000/v1/menu
```
- `-i` shows the headers (the labels on top of the answer). `-H` adds one: the (fake) key.
- No key: `401 Unauthorized`. With the key: `200 OK` and the menu.

## 6. Rate limits: GitHub's, then our own 429
Wait 10 seconds after step 5 (the kitchen allows 5 orders every 10 seconds, and step 5 used one), then:
```
curl -si https://api.github.com/users/octocat | grep -i ^x-ratelimit
python3 customer.py
curl -i -H 'X-API-Key: demo-key-123' localhost:8000/v1/menu
kill %1
```
- GitHub allows 60 requests an hour without logging in; `x-ratelimit-remaining` counts down.
- `customer.py` orders 7 times: 5 x `200`, then `429 Too Many Requests`. The kitchen even says `Retry-After: 10`.
- Don't burn through GitHub's 60 on purpose: the limit is shared by everything on your network.

## Homework (1 minute)
Open the weather address from step 1 in your browser with your own city's latitude and longitude.

Free API Menu (8 free APIs, no sign-up): https://services.airlo.org/autodm/f/7f41800b0c35/API-Menu-Glue-Coder.pdf
