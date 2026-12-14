from typing import Literal
from pydantic import BaseModel, Field  # noqa: E402

class IntentClassification(BaseModel):
    intent: Literal[
        "order_status",
        "check_stock",
        "refund_request",
        "place_order",
        "order_complaint",
    ]
    order_id: str | None = Field(
        default=None,
        description="Mã đơn hàng khách cung cấp (ví dụ: DH001). Trả về null nếu khách không nhắc tới.",
    )
    phone: str | None = Field(
        default=None,
        description="Số điện thoại khách hàng dùng để tra cứu đơn. Trả về null nếu không có.",
    )
