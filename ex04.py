"""
PHÂN TÍCH INPUT/OUTPUT

Input:
    - order_id: int (lấy từ path parameter)

Output THÀNH CÔNG:
    - HTTP 200 OK
    - Body: {"order_id", "code", "payment_status", "method"}

Output THẤT BẠI:
    - order_id không tồn tại -> HTTP 404 Not Found,
      detail: "Payment info not found"
    - Lỗi hệ thống thô không lường trước (ép kiểu sai, logic tính toán
      bên trong bị sập) -> HTTP 500 Internal Server Error, thông báo
      thân thiện, TUYỆT ĐỐI không lộ file/số dòng/stack trace thật.

ĐỀ XUẤT GIẢI PHÁP
Giải pháp 1 - Lưu dạng List, duyệt tuyến tính (Linear Search):
    orders_list = [ {...}, {...}, ... ]
    Tìm kiếm: next((o for o in orders_list if o["id"] == order_id), None)
    -> Phải duyệt qua từng phần tử cho đến khi tìm thấy hoặc hết mảng.
    Độ phức tạp thời gian: O(n).

Giải pháp 2 - Lưu dạng Dict, tra cứu trực tiếp qua Key:
    orders_dict = { order_id: {...}, order_id: {...}, ... }
    Tìm kiếm: orders_dict.get(order_id)
    -> Truy cập trực tiếp qua hash key, không cần duyệt từng phần tử.
    Độ phức tạp thời gian: O(1) trung bình.

    
SO SÁNH & LỰA CHỌN GIẢI PHÁP
Tiêu chí              | Giải pháp 1: Duyệt List         | Giải pháp 2: Dùng Dict
-----------------------|----------------------------------|--------------------------------
Tốc độ tìm kiếm        | O(n) - chậm dần khi dữ liệu tăng | O(1) trung bình - gần như không
                       | (hàng vạn đơn/ngày -> High       | đổi dù dữ liệu tăng lên hàng
                       | Latency)                          | triệu record
-----------------------|----------------------------------|--------------------------------
Bộ nhớ tiêu hao        | Thấp hơn một chút (không cần     | Cao hơn một chút do cấu trúc
                       | bảng hash phụ)                    | hash table lưu thêm key-index,
                       |                                    | nhưng không đáng kể so với lợi
                       |                                    | ích tốc độ mang lại
-----------------------|----------------------------------|--------------------------------
Độ dễ hiểu             | Trực quan, dễ hiểu với người mới | Cần hiểu khái niệm hash map,
                       | (duyệt từng phần tử như mảng      | nhưng cú pháp truy cập
                       | thông thường)                     | orders_dict[key] vẫn rất đơn
                       |                                    | giản
-----------------------|----------------------------------|--------------------------------
Khả năng bảo trì       | Thêm/xóa/tìm đều phải duyệt lại  | Thêm/xóa/tìm theo key đều là
                       | toàn bộ mảng, dễ phát sinh lỗi    | phép toán độc lập, code ngắn
                       | khi logic tìm kiếm lặp lại nhiều  | gọn và tái sử dụng dễ hơn
                       | nơi                                |
-----------------------|----------------------------------|--------------------------------
Bối cảnh phù hợp       | Dữ liệu nhỏ, ít thay đổi, không  | Hệ thống có khối lượng dữ liệu
                       | quan tâm tốc độ tra cứu (demo,    | lớn, tra cứu theo ID là tác vụ
                       | prototype nhỏ)                    | chính, cần phản hồi nhanh (hệ
                       |                                    | thống production thực tế)

KẾT LUẬN LỰA CHỌN:
Chọn Giải pháp 2 (Dict) vì hệ thống phát sinh hàng vạn đơn hàng mỗi
ngày, tra cứu theo order_id là thao tác diễn ra liên tục với tần suất
cao. Dict cho tốc độ tra cứu O(1) không phụ thuộc vào số lượng bản ghi,
giải quyết trực tiếp bài toán High Latency khi dữ liệu lớn, trong khi
chi phí bộ nhớ phụ trội của hash table là chấp nhận được so với lợi ích
về tốc độ mang lại cho hệ thống production.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.testclient import TestClient

app = FastAPI()

orders_list = [
    {"id": 1, "code": "SP001", "payment_status": "PAID", "method": "BANK_TRANSFER"},
    {"id": 2, "code": "SP002", "payment_status": "UNPAID", "method": "NONE"},
    {"id": 3, "code": "SP003", "payment_status": None, "method": "BANK_TRANSFER"},
]

orders_dict = {order["id"]: order for order in orders_list}


@app.get("/orders/{order_id}/payment")
def get_payment_info(order_id: int):
    order = orders_dict.get(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Payment info not found"
        )

    try:
        payment_status_display = order["payment_status"].upper()
        method_display = order["method"].upper()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã xảy ra lỗi hệ thống, vui lòng thử lại sau",
        )

    return {
        "order_id": order["id"],
        "code": order["code"],
        "payment_status": payment_status_display,
        "method": method_display,
    }
