# EP10: Latency vs throughput

Two kinds of "fast". **Latency** = how long ONE request takes (milliseconds). **Throughput** = how many requests get done per second.
Everything here runs on your own machine (localhost), except the ping and the download in step 1.

```
pip install -r requirements.txt
```

## 1. Both numbers, same connection
```
ping -c 5 1.1.1.1                     # Windows: ping -n 5 1.1.1.1
curl -s -o /dev/null -w "1 KB:  %{time_total} seconds\n" "https://speed.cloudflare.com/__down?bytes=1000"
curl -s -o /dev/null -w "50 MB: %{time_total} seconds\n" "https://speed.cloudflare.com/__down?bytes=50000000"
```
Windows PowerShell: use `curl.exe` and `-o NUL`. The tiny file is mostly waiting (latency); the big one is limited by bandwidth (throughput).
Mbps = 50,000,000 x 8 / seconds / 1,000,000.

## 2. Ten workers: same latency, 10x throughput
```
python server.py 10            # terminal 1: EP1's /feed (300 ms fake database), 10 workers
python lat_vs_tput.py 20 10    # terminal 2: 20 requests one at a time, then 10 at once
```

## 3. One worker: the queue
```
python server.py 1
python lat_vs_tput.py 20 10
```
Throughput stays the same; latency goes up because 9 requests wait in line.

## 4. Averages lie: percentiles
```
python server_cached.py        # one worker, 10-second cache
python percentiles.py
```

## 5. The hockey stick
```
python server.py 10
python ramp.py                 # Locust with 10, 20, 40, 60, 80, 100 users, 20 s each
```
Or watch it live: `locust -f locustfile.py --host http://localhost:8000` and open http://localhost:8089 (Charts tab).

Ceiling = workers / time per request = 10 / 0.3 s = about 33 requests per second (Little's Law).

My numbers: [MEASURED.txt](MEASURED.txt).
