import json
from pydantic import ValidationError
from common.llm import chat, last_user, mode
from schemas import IntentClassification

def fake_classifier(messages, tools) -> dict:
    """Classifier giả, trả về dict(content: str, tool_calls: [])"""
    text = last_user(messages).lower()

    if "hoàn tiền" in text:
        data = {"intent": "refund_request", "order_id": "D1101", "phone": "0901234567"}
    elif "còn bao nhiêu" in text or "tồn kho" in text:
        data = {"intent": "check_stock", "order_id": None, "phone": None}
    elif "khiếu nại" in text:
        data = {"intent": "order_complaint", "order_id": "D1101", "phone": "0901234567"}
    elif "đặt" in text:
        data = {"intent": "place_order", "order_id": None, "phone": None}
    else:
        data = {"intent": "order_status", "order_id": "D1101", "phone": None}

    return {"content": json.dumps(data, ensure_ascii=False), "tool_calls": []} #dumps để lấy str


def parse_and_validate(raw: str) -> IntentClassification:
    """Chuyển từ str -> json dict và validate, 
    erroor -> Validation Error, ko thì trả về  model"""
    # TODO: cắt từ '{' đến '}' rồi gọi IntentClassification.model_validate(json.loads(...))
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found")
    msg = raw[start:end+1]
    return IntentClassification.model_validate(json.loads(msg))

def classify_intent(user_text: str) -> IntentClassification:
    messages = [
        {
            "role": "system",
            "content": "Phân loại yêu cầu khách hàng Shopbee. Chỉ trả về JSON.",
        },
        {"role": "user", "content": user_text},
    ]
    reply = chat(
        messages,
        fake=fake_classifier,
        json_schema=IntentClassification.model_json_schema(),
    )
    return parse_and_validate(reply["content"] or "")


if __name__ == "__main__":
    print("mode:", mode())
    samples = [
        'tôi muốn tra cứu đơn hàng "D1101"',
        "sản phẩm Tai nghe Bluetooth X1 còn bao nhiêu?",
        "tôi cần hoàn tiền đơn D1101, SĐT 0901234567",
    ]
    for s in samples:
        print(s, "->", classify_intent(s).model_dump())

    try:
        IntentClassification.model_validate({"intent": "sai_ten"})
    except ValidationError as e:
        print("ValidationError caught ->", e.errors()[0]["msg"])