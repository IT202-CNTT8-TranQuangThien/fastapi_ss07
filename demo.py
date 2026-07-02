from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel
from typing import Optional,Any
from datetime import datetime, timezone
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()

# Dữ liệu giả lập trong bộ nhớ
fake_students = {
    1: {"id": 1, "name": "Nguyen Van A", "status": "active"},
    2: {"id": 2, "name": "Tran Thi C", "status": "locked"},
}


# định nghĩa cấu trúc phản hồi 6 trường
class BaseRespone(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: str
    path:str

# tạo hàm chuẩn hóa cấu trúc (thành công)
def make_success_response(status_code:int, message:str, data: Any, path:str):
    respone_content = BaseRespone(
        statusCode=status_code,
        message=message,
        data= data,
        error=None,
        timestamp=datetime.now(timezone.utc).isoformat(),
        path=path 
    ).dict()
    
    return JSONResponse(status_code=status_code, content=respone_content)


# hàm hỗ trợ tạo respone thống nhất
def create_respone(status_code:int, message: str, data: Any = None, error: Any = None, path:str = ""):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.utcnow().isoformat(),
            "path":path
            
        }
    )

# exceptione xử lý lỗi (422)
@app.exception_handler(RequestValidationError)

def validation_exception_handler(req: Request,exception: RequestValidationError):
    return create_respone(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        
        message="Dữ liệu không hợp lệ",
        error=exception.errors(),
        path=req.url.path
    )
    
# exception xử lí lỗi (404, 403)
@app.exception_handler(HTTPException)

def http_exception_handler(req: Request, exception: HTTPException):
    return create_respone(
        status_code=exception.status_code,
        message=exception.detail,
        path=req.url.path
    )
    
# exception xử lí lỗi 500
@app.exception_handler(Exception)

def global_exception_handler(req: Request, exception: HTTPException):
    print(f"{str(exception)}")
    return create_respone(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Hệ thống gặp sự cố",
        path=req.url.path
    )


@app.get("/students/{id}", status_code=status.HTTP_200_OK)
def get_student(id: int,resquest: Request):
    # tình huống lỗi 500: giả lập nếu sinh viên bấm vào id đặc biệt là 999
    if id == 999:
        raise Exception("Database đã bị sập kết nối!")
    
    # tình huống lỗi 404: kiểm tra sinh viên tồn tại
    student = fake_students.get(id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy sinh viên"
        )
        
    return create_respone(
        status_code=status.HTTP_200_OK,
        message="Lấy thông tin sinh viên thành công",
        data=student,
        path=resquest.url.path
    )
        
    
    # else:
    #     return make_success_response(
    #         status_code=status.HTTP_200_OK,
    #         message="Lấy thông tin sinh viên thành công",
    #         data=student,
    #         path=resquest.url.path
    #     )

