# Lab: Load Balancing với Nginx

Lab này dựng 1 Nginx làm load balancer phía trước 3 backend Python đơn giản
(mỗi backend chỉ trả về tên của chính nó + số thứ tự request), để bạn quan sát
trực quan nginx phân phối traffic như thế nào.

## Chạy lab

```bash
docker compose up --build
```

Sau khi các container chạy, LB nghe ở `http://localhost:8080`.

## 1. Round Robin (mặc định)

```bash
for i in $(seq 1 6); do curl -s http://localhost:8080/; done
```

Kết quả sẽ xoay vòng `web1 -> web2 -> web3 -> web1 -> ...`. Đây là thuật toán
mặc định của nginx khi upstream không khai báo gì thêm.

## 2. Weighted Round Robin

Sửa khối `upstream backend` trong [nginx/nginx.conf](nginx/nginx.conf) sang
biến thể (1) weight, rồi:

```bash
docker compose restart lb
for i in $(seq 1 20); do curl -s http://localhost:8080/; done | sort | uniq -c
```

Quan sát `web1` nhận ~3 lần số request so với `web2`/`web3`.

## 3. Least Connections

`web3` trong `docker-compose.yml` được cấu hình `SLOW_MS=500` (xử lý chậm hơn
0.5s) để giả lập server đang tải nặng. Sửa `nginx.conf` sang biến thể (2)
`least_conn`, restart `lb`, rồi bắn traffic đồng thời để so sánh với round
robin:

```bash
# Cần công cụ load test, ví dụ hey (https://github.com/rakyll/hey)
hey -n 100 -c 20 http://localhost:8080/
```

Với `least_conn`, nginx sẽ dồn ít request hơn vào `web3` vì nó đang "bận" lâu
hơn — khác với round robin (chia đều bất kể server nào đang chậm).

## 4. IP Hash (session stickiness)

Sửa `nginx.conf` sang biến thể (3) `ip_hash`, restart `lb`. Gọi lại nhiều lần
từ cùng một client (máy bạn), bạn sẽ luôn thấy cùng 1 `Server: webX` trả về —
mô phỏng việc giữ session người dùng dính vào đúng 1 backend.

## 5. Health check / Failover

Sửa `nginx.conf` sang biến thể (4) (`max_fails`, `fail_timeout`, `backup`),
restart `lb`. Sau đó tắt một backend đang sống để xem nginx tự động loại nó
ra khỏi vòng xoay:

```bash
docker compose stop web1
for i in $(seq 1 6); do curl -s http://localhost:8080/; done
```

Bạn sẽ thấy traffic không còn rơi vào `web1` nữa (sau khi nó fail đủ
`max_fails` lần). Bật lại `web1` (`docker compose start web1`) và thử lại —
nginx sẽ đưa nó vào vòng xoay trở lại sau `fail_timeout`.

## 6. Theo dõi connection của Nginx

```bash
curl http://localhost:8080/nginx_status
```

`stub_status` cho thấy số connection active, số request đã xử lý — hữu ích để
quan sát khi bạn bắn load test ở các bước trên.

## Dọn dẹp

```bash
docker compose down
```
