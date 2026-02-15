import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Добавляем путь к корневой папке, чтобы импортировать database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

app = FastAPI(title="Golden Dragon API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Golden Dragon API is running on Vercel"}

@app.get("/api/user/{user_id}")
def get_user(user_id: int):
    user = db.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    orders = db.get_user_track_codes(user_id)
    return {
        "customer_code": user["customer_code"],
        "balance": user["balance"],
        "orders_count": len(orders),
        "delivered_count": sum(1 for o in orders if o[2] == "Доставлен")
    }

@app.get("/api/orders/{user_id}")
def get_orders(user_id: int):
    orders = db.get_user_track_codes(user_id)
    result = []
    for o in orders:
        result.append({
            "track_code": o[0],
            "description": o[1],
            "status": o[2],
            "date": str(o[3]) if o[3] else ""
        })
    return {"orders": result}

@app.get("/api/exchange_rates")
def get_exchange_rates():
    rates = db.get_exchange_rates()
    result = []
    for r in rates:
        result.append({
            "code": r[0],
            "rate": r[1],
            "flag": r[2],
            "name": r[3]
        })
    return {"rates": result}

@app.get("/api/track/{track_code}")
def track_order(track_code: str):
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT track_code, status, description, created_date, u.customer_code
        FROM track_codes tc
        LEFT JOIN users u ON tc.user_id = u.user_id
        WHERE track_code = ?
    """, (track_code.upper(),))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Track code not found")
    return {
        "track_code": row[0],
        "status": row[1],
        "description": row[2],
        "date": str(row[3]) if row[3] else "",
        "customer_code": row[4]
    }

# Для локального запуска (необязательно)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
