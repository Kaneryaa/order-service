# order-service

Requires existing users and products on ports 8001 and 8002. Calculates totals in cents.

Run `python3 app.py` with Python 3.10+. Check `http://127.0.0.1:8003/health`.
Demo data lives in memory and resets when the backend restarts.

```sh
curl -H 'Content-Type: application/json' -d '{"user_id":1,"product_id":1,"quantity":2}' http://127.0.0.1:8003/orders
curl http://127.0.0.1:8003/orders
curl http://127.0.0.1:8003/orders/1
```
