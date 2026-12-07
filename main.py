import sqlite3
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, HTTPException, Header
import secrets
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

TOKENS = {}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class LoginIn(BaseModel):
    email: str
    password: str

class CarIn(BaseModel):
    name: str
    tag: str
    price_per_day: int
    seats: int
    power: int
    gearbox: str
    color: str
    shape: str
    description: str

class UserIn(BaseModel):
    name : str
    email : str
    password : str

@app.post("/api/auth/login")
def login(dannye: LoginIn):
    with atkrit_bazu() as db:
        rows = db.execute("SELECT * FROM users WHERE email = ?", (dannye.email, )).fetchone()
        if rows == None:
            raise HTTPException(status_code=401, detail="[хуйняч нейкая]")
        if rows["password"] != dannye.password:
            raise HTTPException(status_code=401, detail="Неверный email или пароль")
        token = secrets.token_hex(16)        
        answer = {"token": token, "name": rows["name"], "email": dannye.email, "is_admin": rows["is_admin"]}
        TOKENS[token] = {"email": rows["email"], "is_admin": rows["is_admin"]}
        return answer

@app.post("/api/auth/registration")
def registration(dannye: UserIn):
    with atkrit_bazu() as db:
        rows = db.execute("SELECT * FROM users WHERE email = ?", (dannye.email, )).fetchone()
        if rows is None:
            db.execute("INSERT INTO users (name, email, password) VALUES (?,?,?)", (dannye.name, dannye.email, dannye.password))
        else:
            raise HTTPException(status_code=409, detail="[пиздааа]")
        
    return


@app.get("/api/admin/check")
def check(authorization: str | None = Header(default=None)):
    return proverka_admina(authorization)

def proverka_admina(authorization: str | None = Header(default=None)):
    if authorization is None:
         raise HTTPException(status_code=401, detail="[ты пидор а не админ]")
    token = authorization.replace("Bearer ", "")
    dannye = TOKENS.get(token)
    if dannye is None:
        raise HTTPException(status_code=401, detail="[иди нахцууууй]")
    if dannye["is_admin"] != 1:
        raise HTTPException(status_code=403, detail="[откаазано]")
    return dannye

def proverka_vxoda(authorization : str | None = Header(default=None)):
    if authorization == None:
        raise HTTPException(status_code=403, detail="[пон]")
    token = authorization.replace("Bearer ", "")
    dannye = TOKENS.get(token)
    if dannye is None:
        raise HTTPException(status_code=404, detail="[динахц]")
    return dannye


def atkrit_bazu():
    connection = sqlite3.connect("car_database.db")
    connection.row_factory = sqlite3.Row
    return connection

@app.get("/api/cars")
def get_cars():
    with atkrit_bazu() as db:
        rows = db.execute("SELECT * FROM cars").fetchall()
        return [dict(row) for row in rows]
        


@app.post("/api/cars")
def dobavit_mashinu(dannye: CarIn, authorization : str | None = Header(default=None)):
    proverka_admina(authorization)
    with atkrit_bazu() as db:
            db.execute("INSERT INTO cars (name, tag, price_per_day, seats, power, gearbox, color, shape, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (dannye.name, dannye.tag, dannye.price_per_day, dannye.seats, dannye.power, dannye.gearbox, dannye.color, dannye.shape, dannye.description))
    return

@app.put("/api/cars/{car_id}")
def izmenit_mazhinu(dannye: CarIn, car_id: int, authorization : str | None = Header(default=None)):
    proverka_admina(authorization)
    with atkrit_bazu() as db:
        dablu = db.execute("UPDATE cars SET name=?, tag=?, price_per_day=?, seats=?, power=?, gearbox=?, color=?, shape=?, description=? WHERE id = ?", (dannye.name, dannye.tag, dannye.price_per_day, dannye.seats, dannye.power, dannye.gearbox, dannye.color, dannye.shape, dannye.description, car_id))
        if dablu.rowcount == 0:
            raise HTTPException(status_code=404, detail="[не-а]")
        return

@app.delete("/api/cars/{car_id}")
def udalit_tachku(car_id : int, authorization : str | None = Header(default=None)):
    proverka_admina(authorization)
    with atkrit_bazu() as db:
        dablu = db.execute("DELETE FROM cars WHERE id = ?", (car_id,))
        if dablu.rowcount == 0:
            raise HTTPException(status_code=404, detail = "[ashibochka]")
        return 

class DanyeBroni(BaseModel):
    user_email : str
    car_id: int
    date_from: str
    date_to: str
    days: int
    total: int


@app.get("/api/bookings")
def poluchit_broni(user_email : str):
    with atkrit_bazu() as db:
        rows = db.execute("SELECT * FROM bron WHERE user_email = ?", (user_email, ))
        return [dict(row) for row in rows]


@app.post("/api/bookings")
def zozdat_bron(dannye: DanyeBroni):
    with atkrit_bazu() as db:
        rows = db.execute("SELECT * FROM bron WHERE date_from < ? AND date_to > ? AND car_id = ?", (dannye.date_to, dannye.date_from, dannye.car_id)).fetchone()
        if rows != None:
            raise HTTPException(status_code=409, detail="[занятоотказано]")
        db.execute("INSERT INTO bron (user_email, car_id, date_from, date_to, days, total) VALUES (?,?,?,?,?,?)", (dannye.user_email, dannye.car_id, dannye.date_from, dannye.date_to, dannye.days, dannye.total))
        return

@app.delete("/api/bookings/{id}")
def delete_book(id : int, authorization: str | None = Header(default=None)):
    proverka_vxoda(authorization)
    with atkrit_bazu() as db:
        dablu = db.execute("DELETE FROM bron WHERE id = ?", (id, ))
        if dablu.rowcount == 0:
            raise HTTPException(status_code=404, detail="[ашыбка]")
    return

@app.get("/api/admin/bookings")
def poluchitall_broni(authorization: str | None = Header(default=None)):
    proverka_admina(authorization)
    with atkrit_bazu() as db:
        rows = db.execute("SELECT * FROM bron").fetchall()
        result = []
        for row in rows:
            car = db.execute("SELECT * FROM cars WHERE id = ?", (row["car_id"],)).fetchone()
            item = dict(row)
            item["car_name"] = car["name"] if car else None
            result.append(item)
        return result
        

@app.delete("/api/admin/bookings/{id}")
def udalit_bron(id : int, authorization : str | None = Header(default=None)):
    proverka_admina(authorization)
    with atkrit_bazu() as db:
        dablu = db.execute("DELETE FROM bron WHERE id = ?", (id,))
        if dablu.rowcount == 0:
            raise HTTPException(status_code=404, detail = "[ashibochka]")
        return
