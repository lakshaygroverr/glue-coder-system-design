# Episode 7: What is an API? Call real APIs, click through a pretend "Sign in with Google", build your own API, then spam it

Every command from the video, in order. You need Python 3.9+ and `curl` (macOS and Linux have it; on Windows use `curl.exe`
in PowerShell, because plain `curl` there is a different command). Optional apps from the video: a web browser, VS Code, and [Bruno](https://www.usebruno.com/) (API client). Only `weather.py` and `customer.py` need one extra package:
```
pip install requests
```
The public APIs used here (Open-Meteo, GitHub) are free and need no sign-up and no key. `signin.py` and `kitchen.py` are tiny
servers that only listen on `127.0.0.1` (this computer), so nobody else can reach them.

The only API key in this folder, `demo-key-123`, is FAKE. Never put a real key in code you share.

---

## 1. What is an API? Call a weather API from your browser's address bar
Paste these into your browser (no app, no code):
```
https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=43.65&longitude=-79.38
https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=19.07&longitude=72.88
```
- `/v1/forecast` is the endpoint (the dish). Everything after `?` is the order: what you want, and where.
- 43.65, -79.38 is downtown Toronto; 19.07, 72.88 is Mumbai. Try your own city's latitude and longitude.
- The answer is JSON: no page, just data. Tick "Pretty-print" (Chrome) or use Firefox's JSON viewer to read it easily.
- Same thing in a terminal: `curl "https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=43.65&longitude=-79.38"`

## 2. "Sign in with Google": who's the waiter? (a PRETEND Google, in the browser)
```
python3 signin.py
```
Then open http://localhost:7000 and click **Sign in with Google**. The password is `hunter2` (fake).
- localhost:7000 is the app ("Glue Weather"). The button sends you to the pretend Google on localhost:9000: a different address.
- You type the password on the "Google" page only. Google sends you back to the app with a token (a ticket) in the address.
- The app shows the ticket to Google's API (`/me`, header `Authorization: Bearer <token>`) and gets name + email. Never the password.
- Real Google does this with OAuth, plus much more security. Try the API yourself: `curl localhost:9000/me` says `no valid token`.

## 3. Where else are APIs hiding? A weather app = two APIs glued together
Open `weather.py` in VS Code (or any editor), then in its terminal:
```
python3 weather.py Toronto
python3 weather.py Mumbai
python3 weather.py 'Mexico City'
```
The geocoding API turns a city name into a latitude and longitude, and the forecast API turns those into the weather.
One API's answer becomes the next API's order. (Toronto reads a little different from step 1, because the geocoder's
Toronto point is a few km away from downtown.)

## 4. What comes back? JSON, a status code, and how fast (in an API client)
The `bruno/` folder is a ready-made collection for [Bruno](https://www.usebruno.com/), a free API client (no account needed):
open Bruno, choose **Open Collection**, pick the `bruno` folder, then click a request and **Send**.
- `1 Weather Toronto`: `200 OK`, the time it took, and the JSON, already pretty.
- `2 GitHub octocat`: GitHub's mascot as data (name, public_repos, followers).
- `3 GitHub nobody`: a user that doesn't exist -> `404 Not Found`.
The status code says what happened before your program reads the answer. Terminal version:
```
curl -s -o /dev/null -w '%{http_code} in %{time_total} s
' "https://api.open-meteo.com/v1/forecast?current=temperature_2m&latitude=43.65&longitude=-79.38"
curl -s -o /dev/null -w '%{http_code}
' https://api.github.com/users/nobody-here-glue-xyz
```

## 5. API keys: our own kitchen
```
python3 kitchen.py
```
In Bruno, open `4 Kitchen menu` and **Send**: `401 Unauthorized` (no key). Open the **Headers** tab, switch ON `X-API-Key: demo-key-123`,
**Send** again: `200 OK` and the menu. Terminal version:
```
curl -i localhost:8000/v1/menu
curl -i -H 'X-API-Key: demo-key-123' localhost:8000/v1/menu
```

## 6. Rate limits: GitHub's, then our own 429
Wait 10 seconds after step 5 (the kitchen allows 5 orders every 10 seconds), keep `kitchen.py` running, then in another terminal:
```
curl -si https://api.github.com/users/octocat | grep -i ^x-ratelimit
python3 customer.py
curl -i -H 'X-API-Key: demo-key-123' localhost:8000/v1/menu
```
- GitHub allows 60 requests an hour without logging in; `x-ratelimit-remaining` counts down.
- `customer.py` orders 7 times: 5 x `200`, then `429 Too Many Requests`. The kitchen even says `Retry-After: 10`.
- Don't burn through GitHub's 60 on purpose: the limit is shared by everything on your network.

## Homework (1 minute)
Open the weather address from step 1 in your browser with your own city's latitude and longitude.

Free API Menu (8 free APIs, no sign-up): https://services.airlo.org/autodm/f/7f41800b0c35/API-Menu-Glue-Coder.pdf
