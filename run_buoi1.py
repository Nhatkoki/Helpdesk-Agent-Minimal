import io
from contextlib import redirect_stdout
from pathlib import Path
from agent import run_agent
from common.llm import mode

SAMPLES = [
    'Tôi muốn tra cứu đơn hàng "D1101"',
    "Sản phẩm Tai nghe Bluetooth X1 còn bao nhiêu?",
    "Kiểm tra giúp tôi đơn hàng D9999 xem đang ở đâu",
]


def main():
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        print(f"Mode: {mode()}")
        print("=" * 60)
        for idx, query in enumerate(SAMPLES, start=1):
            print(f"\n[Câu hỏi {idx}] {query}")
            answer = run_agent(query, max_steps=5, max_repeats=2)
            print(f"  [answer] {answer}")

    output_text = buffer.getvalue()
    print(output_text)

    runs_dir = Path(__file__).resolve().parent / "runs"
    runs_dir.mkdir(exist_ok=True)
    out_file = runs_dir / "buoi1.txt"
    out_file.write_text(output_text, encoding="utf-8")
    print(f"Saved output to {out_file}")


if __name__ == "__main__":
    main()
