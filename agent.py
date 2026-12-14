import json
from common.llm import assistant_msg, chat, last_user, mode, tool_msg, tool_results
from intent_classifier import classify_intent
from tools import TOOL_SCHEMAS, TOOLS

SYSTEM = (
    "Bạn là trợ lý Helpdesk của Shopbee. "
    "Dùng tool để tra cứu đơn hàng hoặc tồn kho trước khi trả lời ngắn gọn bằng tiếng Việt."
)


def fake_agent(messages, tools) -> dict:
    """Giả lập model cho 3 tình huống: loop, budget, và bình thường có gọi tool."""
    text = last_user(messages).lower()
    seen = tool_results(messages)

    # 1) Tình huống kẹt lặp cùng 1 tool + cùng tham số -> kích hoạt Loop Detector
    if "loop" in text or "d9999" in text:
        return {
            "content": None,
            "tool_calls": [
                {"id": f"c{len(messages)}", "name": "check_order", "args": {"order_id": "D9999"}}
            ],
        }

    # 2) Tình huống gọi nhiều bước với tham số khác nhau -> kích hoạt Step Budget
    if "budget" in text:
        return {
            "content": None,
            "tool_calls": [
                {"id": f"c{len(seen)}", "name": "check_order", "args": {"order_id": f"D900{len(seen) + 1}"}}
            ],
        }

    # 3) Tình huống bình thường — Lượt 1: chưa có kết quả tool -> đề xuất gọi tool
    if not seen:
        if "còn bao nhiêu" in text or "tồn kho" in text:
            product = "Bàn phím AURA" if "bàn phím" in text else "Tai nghe Bluetooth X1"
            return {
                "content": None,
                "tool_calls": [{"id": "c0", "name": "check_stock", "args": {"product_name": product}}],
            }
        if "đơn" in text or "d1101" in text or "hoàn tiền" in text:
            return {
                "content": None,
                "tool_calls": [{"id": "c0", "name": "check_order", "args": {"order_id": "D1101"}}],
            }
        return {
            "content": "Yêu cầu của bạn đã được ghi nhận và chuyển cho nhân viên Shopbee hỗ trợ.",
            "tool_calls": [],
        }

    # 3) Tình huống bình thường — Lượt 2: đã có kết quả tool -> tổng hợp câu trả lời
    last = seen[-1]
    if not last.get("found"):
        return {"content": last.get("error", "Không tìm thấy thông tin."), "tool_calls": []}

    if "order" in last:
        o = last["order"]
        return {
            "content": f"Đơn {o['order_id']} ({o['product']}) hiện {o['status']}, dự kiến giao {o['eta']}.",
            "tool_calls": [],
        }

    if "items" in last:
        lines = [f"{it['name']}: còn {it['stock']} cái (giá {it['price']:,}đ)" for it in last["items"]]
        return {"content": "Thông tin tồn kho: " + "; ".join(lines), "tool_calls": []}

    return {"content": "Đã xử lý yêu cầu.", "tool_calls": []}

def run_agent(
    user_text: str,
    max_steps: int = 5,
    max_repeats: int | None = 2,
) -> str:
    # Bước 0: Phân loại ý định (Tính năng 1)
    triage = classify_intent(user_text)
    print(f"  [triage] {triage.model_dump()}")

    messages = [
        {"role": "system", "content": f"{SYSTEM}\nPhân loại: {triage.model_dump()}"},
        {"role": "user", "content": user_text},
    ]
    seen: dict[str, int] = {}
    step = 0

    while step < max_steps:
        step += 1

        # TODO 5: Gọi chat(messages, TOOL_SCHEMAS, fake=fake_agent)
        #         và lưu vào messages bằng assistant_msg(reply)
        reply = chat(messages, TOOL_SCHEMAS, fake=fake_agent)
        messages.append(assistant_msg(reply))
        # TODO 6: Kiểm tra điều kiện dừng #1:
        #         nếu reply["tool_calls"] rỗng -> return f"DONE (step {step}): {reply['content']}"
        if not reply["tool_calls"]:                        # stop condition #1: final answer
            return f"DONE after {step} steps: {reply['content']}"
        # TODO 7: Duyệt for call in reply["tool_calls"]:
        #   a) Tạo key = call["name"] + json.dumps(call["args"], sort_keys=True)
        #   b) Tăng seen[key] = seen.get(key, 0) + 1
        #   c) Điều kiện dừng #3 (Loop Detector):
        #      nếu max_repeats and seen[key] > max_repeats -> return thông báo loop detected + hand off
        #   d) Thực thi tool: fn = TOOLS.get(call["name"])
        #      result = fn(**call["args"]) if fn else {"error": f"unknown tool {call['name']}"}
        #      print(f"  step {step}: {call['name']}({call['args']}) -> {result}")
        #   e) Lưu kết quả: messages.append(tool_msg(call["id"], result))
        for call in reply["tool_calls"]:                   # harness runs the tools
            key = call["name"] + json.dumps(call["args"], sort_keys=True)
            seen[key] = seen.get(key, 0) + 1
            if max_repeats and seen[key] > max_repeats:
                return f"STOPPED (loop detected in tool {call["name"]}) -> chuyển nhân viên hỗ trợ."
            
            fn = TOOLS.get(call["name"])
            result = fn(**call["args"]) if fn else {"error": f"unknown tool {call['name']}"}
            print(f"  step {step}: {call['name']}({call['args']}) -> {result}")
            messages.append(tool_msg(call["id"], result))

    # Điều kiện dừng #2 (Step Budget)
    return f"STOPPED (budget exhausted after {max_steps} steps) -> chuyển nhân viên hỗ trợ."


if __name__ == "__main__":
    print("mode:", mode())

    print("\n=== 1. Bình thường: Tra đơn hàng ===")
    print(run_agent('Tôi muốn tra cứu đơn hàng "D1101"'))

    print("\n=== 2. Bình thường: Kiểm tra tồn kho ===")
    print(run_agent("Sản phẩm Tai nghe Bluetooth X1 còn bao nhiêu?"))

    print("\n=== 3. Test Loop Detector (max_steps=5, max_repeats=2) ===")
    print(run_agent("Test loop kiểm tra đơn D9999", max_steps=5, max_repeats=2))

    print("\n=== 4. Test Step Budget (max_steps=3, max_repeats=2) ===")
    print(run_agent("Test budget tra nhiều đơn liên tiếp", max_steps=3, max_repeats=2))