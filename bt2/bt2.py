from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

class StatusUpdate(BaseModel):
    status: str

class OrderResponse(BaseModel):
    id: int
    customer_name: str
    status: str

@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.put("/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
        
    if data.status not in ["PENDING", "SHIPPING", "DELIVERED"]:
        raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")
        
    order["status"] = data.status
    return order