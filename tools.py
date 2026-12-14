import json
from pathlib import Path
from common.llm import tool_schema

DATA_DIR = Path(__file__).resolve().parent / "data"


def _load_json(filename: str) -> list[dict]:
    file_path = DATA_DIR / filename
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        return json.loads(content)


def check_order(order_id: str) -> dict:
    # Nếu thấy -> return {"found": True, "order": order}
    # Nếu không thấy -> return {"found": False, "error": f"Không tìm thấy đơn hàng {order_id}"}
    for order in _load_json("orders.json"):
        if order_id.strip().upper() == order["order_id"]:
            return {"found": True, "order": order}
    
    return {"found": False, "error": f"Không tìm thấy đơn hàng {order_id}"}


def check_stock(product_name: str) -> dict:
    # Nếu thấy -> return {"found": True, "items": matches}
    # Nếu không thấy -> return {"found": False, "error": f"Không tìm thấy sản phẩm '{product_name}'"}
    matches = []
    for product in _load_json("inventory.json"):
        if product_name.strip().lower() in product["name"].strip().lower():
            matches.append(product)
    if matches:
        return {"found": True, "items": matches}
    return {"found": False, "error": f"Không tìm thấy sản phẩm '{product_name}'"}

TOOLS = {
    "check_order": check_order,
    "check_stock": check_stock,
}

TOOL_SCHEMAS = [
    tool_schema(
        "check_order",
        "Tra cứu thông tin và trạng thái đơn hàng theo mã đơn (ví dụ: D1101).",
        {"order_id": {"type": "string", "description": "Mã đơn hàng cần tra cứu"}},
    ),
    tool_schema(
        "check_stock",
        "Kiểm tra số lượng tồn kho và giá sản phẩm theo tên sản phẩm.",
        {"product_name": {"type": "string", "description": "Tên sản phẩm cần kiểm tra"}},
    ),
]


if __name__ == "__main__":
    print(check_order("D1101"))
    print(check_order("D9999"))
    print(check_stock("Tai nghe Bluetooth X1"))
    print(check_stock("Laptop không tồn tại"))
