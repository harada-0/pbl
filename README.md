
# ニュースAPI連携アプリ（学習用）

このアプリは、授業で扱った **HTML / JavaScript / Python / WebAPI / REST / GET**
をすべて使うための最小構成アプリです。

---

## フォルダ構成
```
news_api_app/
├─ backend/
│  ├─ main.py          # FastAPI（REST API）
│  ├─ requirements.txt # 必要ライブラリ
│  └─ .env.example     # APIキー設定例
└─ frontend/
   ├─ index.html       # HTML
   └─ app.js           # JavaScript
```

---

## 起動方法
1. NewsAPI で APIキーを取得
2. `.env.example` を `.env` にコピー
3. `pip install -r requirements.txt`
4. `uvicorn main:app --reload`
5. `index.html` をブラウザで開く
