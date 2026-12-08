# EP09: Frontend vs backend (the one-cent shop)

Two identical shops. One difference: who decides the price. Python 3 standard library only, nothing to install.
Everything runs on your own machine (127.0.0.1). No real money, no real payments, the API key is fake.

```
python3 shop.py
```

Then open:

| Page | What it shows |
|------|---------------|
| http://127.0.0.1:7200/shop1 | The backend **trusts** the price the browser sends. Edit the price in DevTools, click Buy, you pay $0.01. |
| http://127.0.0.1:7200/shop2 | The backend looks the price up in its **own** catalog. The edited price is rejected. |
| http://127.0.0.1:7200/weather | An API key pasted into frontend code. Press Ctrl+U (View Source): anyone can read it. |

## The trick, in the browser
1. Open shop 1 and press Ctrl+Shift+I (developer tools).
2. Click the inspect arrow (top left of DevTools), then click the price.
3. Press F2 (Edit as HTML), change `$149.99` to `$0.01`, press Ctrl+Enter.
4. Click **Buy now**. Shop 1: charged $0.01. Do the same on shop 2: rejected.

## The trick, without a page (terminal)
```
curl localhost:7200/api/shop1/checkout -d '{"item": "headphones", "price": 0.01}'    -> {"charged": 0.01}
curl localhost:7200/api/shop1/checkout -d '{"item": "headphones", "price": -50}'     -> {"charged": -50}
curl localhost:7200/api/shop2/checkout -d '{"item": "headphones", "price": 0.01}'    -> {"error": "price changed. The real price is $149.99"}
curl localhost:7200/api/shop2/checkout -d '{"item": "headphones", "price": 149.99}'  -> {"charged": 149.99}
```

## The rule
Never trust the client. The backend calculates prices from its own data, checks every request, and keeps every secret.
Only try this on apps you own.
