# 🛍️ AI-Powered Product Recommendation App

A simple **FastAPI + SQLite** web app that recommends products using **TF-IDF + Cosine Similarity**.

---

## 🚀 Features
- User authentication (Signup, Login, Logout)
- Admin panel (Add/Delete products)
- Product listing with details
- AI-powered product recommendations
- Built with **FastAPI + Jinja2 + SQLite**

---

## 📂 Project Structure

.
├── main.py # FastAPI app
├── database.py # Database connection (SQLite + SQLAlchemy)
├── models.py # SQLAlchemy models
├── schemas.py # Pydantic schemas
├── products.json # Sample product dataset
├── templates/ # HTML templates (Jinja2)
├── static/ # CSS/JS/Images
├── requirements.txt # Python dependencies
├── .env.example # Example environment variables
└── README.md # Setup instructions


---

## ⚙️ Setup Instructions

### 1. Clone the repo / unzip the folder
```bash
git clone <your-repo-url>
cd ai_recommendation

2. Create virtual environment

python3 -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

3. Install dependencies

pip install -r requirements.txt

4. Configure environment

Copy .env.example → .env and edit values:

SECRET_KEY=supersecret
ALGORITHM=HS256
DATABASE_URL=sqlite:///./app.db

5. Run the app

uvicorn main:app --reload

App will run at 👉 http://127.0.0.1:8000
📊 Recommendation Logic

    Uses TF-IDF vectorization on product descriptions.

    Computes cosine similarity between products.

    For each product, shows 3 most similar products.

👨‍💻 Admin Usage

    Go to /admin to manage products.

    Add / Delete products.

    Products auto-loaded from products.json if DB is empty.

📝 Notes

    Do not share .env (contains your secret key).

    Use .env.example when sharing code.


---

⚡ Next Step: I can generate the **`requirements.txt`** for you (so others can install easily). Do you want me to create that file now?
