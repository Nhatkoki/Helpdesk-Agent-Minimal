# Helpdesk Agent — Shopbee

Cửa hàng bán phụ kiện công nghệ & đồ gia dụng online, hỗ trợ khách hàng qua chat

## 5 loại yêu cầu khách hay gửi

1. order_status — Tra cứu đơn hàng (gọi tool tra đơn)
   - Ví dụ: tôi muốn tra cứu đơn hàng "D1101"
2. check_stock — Kiểm tra tồn kho (gọi tool tra kho)
   - Ví dụ: sản phẩm Tai nghe Bluetooth X1 này số lượng còn bao nhiêu
3. refund_request — Hoàn tiền (tra đơn để kiểm tra trạng thái/điều kiện hoàn)
   - Ví dụ: tôi cần hoàn tiền đơn D1101, SĐT 0901234567
4. place_order — Đặt hàng (có thể kiểm tra tồn kho sản phẩm khách muốn mua rồi hướng dẫn đặt)
   - Ví dụ: Tôi muốn đặt 2 sản phẩm Bàn phím AURA
5. order_complaint — Khiếu nại đơn hàng (ghi nhận mã đơn nếu có + bàn giao nhân viên xử lý)
   - Ví dụ: đơn D1101 không đạt yêu cầu, SĐT 0901234567