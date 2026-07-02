'''
Test Case 1 (order_id = 999): 
->Kết quả hiện tại: HTTP 200 OK đi kèm Body {"message": "Order not found"}.
-> Kết quả đúng mong muốn: HTTP 404 Not Found đi kèm Body lỗi chuẩn {"detail": "Order not found"}.
-> Lỗi phát hiện: Sai mã trạng thái HTTP (Incorrect Status Code). Hệ thống phản hồi thành công (200) cho một tài nguyên không tồn tại.
'''

'''
Test Case 2 (order_id = 1): 
-> Kết quả hiện tại: HTTP 200 OK nhưng trả về toàn bộ dữ liệu thô bao gồm cả "profit_margin": 0.25 và "supplier_id": "SUP_DELL_01".
-> Kết quả đúng mong muốn: HTTP 200 OK và chỉ chứa các trường thông tin công khai (id, customer_name, total_amount).
Lỗi phát hiện: Lộ dữ liệu nhạy cảm (Sensitive Data Exposure) do trả về trực tiếp đối tượng từ database mà không qua bộ lọc dữ liệu đầu ra (Response Model).
'''






from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

orders_db = [
    {
        "id": 1,
        "customer_name": "Nguyen Van A",
        "total_amount": 1500000.0,
        "profit_margin": 0.25,
        "supplier_id": "SUP_DELL_01"
    },
    {
        "id": 2,
        "customer_name": "Tran Thi B",
        "total_amount": 350000.0,
        "profit_margin": 0.30,
        "supplier_id": "SUP_LOGI_02"
    }
]

class OrderInternal(BaseModel):
    id: int
    customer_name: str
    total_amount: float
    profit_margin: float
    supplier_id: str

class OrderResponse(BaseModel):
    id: int
    customer_name: str
    total_amount: float

@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order_detail(order_id: int):
    for order in orders_db:
        if order["id"] == order_id:
            return order
            
    raise HTTPException(status_code=404, detail="Order not found")