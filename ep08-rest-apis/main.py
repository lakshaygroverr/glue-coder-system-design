# Glue City garage: a tiny REST API in the style of an open-world game. Fan-made demo, not affiliated with any game.
#   pip install "fastapi[standard]"      then:   fastapi dev main.py      docs: http://127.0.0.1:8000/docs
from fastapi import FastAPI, HTTPException, Header, Response
from pydantic import BaseModel

app = FastAPI(title="Glue City Garage API")
PRICES = {"Neon Coupe": 45000, "Beach Buggy": 12000, "Police Cruiser": 30000}
cash = 100000
cars = {}       # id -> car. Lives in memory, gone when the server restarts.
next_id = 1
stars = 0       # wanted level, 0 to 5
seen = {}       # Idempotency-Key -> the first response for that key

class Car(BaseModel):
    model: str
    color: str = "black"

class Wanted(BaseModel):
    stars: int

@app.get("/cars")
def list_cars():
    return {"cash": cash, "cars": list(cars.values())}

@app.get("/cars/{car_id}")
def get_car(car_id: int):
    if car_id not in cars:
        raise HTTPException(status_code=404, detail="Car not found in your garage")
    return cars[car_id]

@app.post("/cars", status_code=201)
def buy_car(car: Car, idempotency_key: str | None = Header(default=None)):
    global cash, next_id
    if idempotency_key in seen:
        return seen[idempotency_key]          # same key again: no second charge
    if car.model not in PRICES:
        raise HTTPException(status_code=400, detail=f"Pick one of: {', '.join(PRICES)}")
    if cash < PRICES[car.model]:
        raise HTTPException(status_code=400, detail="Not enough cash")
    cash -= PRICES[car.model]
    cars[next_id] = {"id": next_id, **car.model_dump(), "cash_left": cash}
    next_id += 1
    if idempotency_key:
        seen[idempotency_key] = cars[next_id - 1]
    return cars[next_id - 1]

@app.put("/cars/{car_id}")
def respray_car(car_id: int, car: Car):
    if car_id not in cars:
        raise HTTPException(status_code=404, detail="Car not found in your garage")
    cars[car_id] = {**cars[car_id], **car.model_dump()}
    return cars[car_id]

@app.delete("/cars/{car_id}")
def sell_car(car_id: int):
    if car_id not in cars:
        raise HTTPException(status_code=404, detail="Car not found in your garage")
    del cars[car_id]
    return Response(status_code=204)

@app.put("/wanted-level")
def set_wanted(w: Wanted):                    # idempotent: send it 10 times, still the same stars
    global stars
    stars = max(0, min(5, w.stars))
    return {"stars": stars}

@app.post("/crimes")
def commit_crime():                           # NOT idempotent: every call adds a star
    global stars
    stars = min(5, stars + 1)
    return {"stars": stars}
