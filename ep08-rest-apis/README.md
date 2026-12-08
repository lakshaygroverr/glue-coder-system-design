# Episode 8: REST APIs explained with a GTA-style garage (GET, POST, PUT, DELETE, status codes, idempotency)

Every demo from the video. You need Python 3.9+. Optional apps from the video: a web browser, VS Code, and [Bruno](https://www.usebruno.com/) (API client; open the `bruno/` folder as a collection).
```
pip install "fastapi[standard]"
fastapi dev main.py          # the Glue City Garage API on http://127.0.0.1:8000  (docs: /docs)
```
`main.py` is a fan-made demo, not affiliated with any game. It only listens on `127.0.0.1` (this computer). Real results from our run are in `MEASURED.txt`.

## 1. A real REST API: Wikipedia pageviews
```
curl "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Grand_Theft_Auto_VI/daily/20261101/20261119"
```

## 2. Resources + the four verbs
```
curl localhost:8000/cars                                                           # GET    list your garage
curl -X POST localhost:8000/cars -H "content-type: application/json" -d '{"model": "Neon Coupe", "color": "pink"}'   # POST   buy (201 Created)
curl localhost:8000/cars/1                                                         # GET    one car
curl -X PUT localhost:8000/cars/1 -H "content-type: application/json" -d '{"model": "Neon Coupe", "color": "gold"}'  # PUT    respray
curl -X DELETE localhost:8000/cars/1                                               # DELETE sell (204 No Content)
```

## 3. Status codes: break it on purpose
`/cars/99` (404), model `Tank` (400), no model at all (422), `DELETE /cars` (405). The Bruno collection has each one numbered.

## 4. Idempotency: why a checkout can charge you twice
- `python shop.py` then POST the same order twice: two orders, charged twice.
- `PUT /wanted-level` twice = same result (idempotent). `POST /crimes` twice = two crimes (not idempotent).
- Send `Idempotency-Key: order-777` twice with `POST /cars`: the same car comes back, cash is charged once.
