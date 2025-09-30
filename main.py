import json
from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from passlib.hash import bcrypt
from jose import jwt
from database import SessionLocal, engine, Base
from models import User, Product
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SECRET_KEY = "supersecret"
ALGORITHM = "HS256"

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

Base.metadata.create_all(bind=engine)


# ---- Dependency ----
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---- Load products from JSON if empty ----
def load_products():
    db = SessionLocal()
    if db.query(Product).count() == 0:
        with open("products.json", "r") as f:
            data = json.load(f)
            for p in data:
                product = Product(
                    name=p["name"],
                    category=p["category"],
                    description=p["description"],
                    price=p["price"],
                    image=p["image"]
                )
                db.add(product)
        db.commit()
    db.close()


load_products()


# ---- Auth Pages ----
@app.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/signup")
def signup(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    if db.query(User).filter(User.username == username).first():
        return templates.TemplateResponse(
            "signup.html", {"request": request, "message": "Username already exists"}
        )
    hashed_pw = bcrypt.hash(password)
    user = User(username=username, password=hashed_pw)
    db.add(user)
    db.commit()
    return RedirectResponse("/login", status_code=303)


@app.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == username).first()
    if not user or not bcrypt.verify(password, user.password):
        return templates.TemplateResponse(
            "login.html", {"request": request, "message": "Invalid username or password"}
        )
    token = jwt.encode({"sub": user.username}, SECRET_KEY, algorithm=ALGORITHM)
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("token", token)
    return response


@app.get("/logout")
def logout():
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie("token")
    return response


# ---- Pages ----
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return templates.TemplateResponse(
        "products.html", {"request": request, "products": products}
    )


@app.get("/product/{product_id}", response_class=HTMLResponse)
def product_detail(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    products = db.query(Product).all()

    if not product:
        return templates.TemplateResponse(
            "products.html", {"request": request, "products": products, "message": "Product not found"}
        )

    # Recommendation
    descriptions = [p.description for p in products]
    tfidf = TfidfVectorizer(stop_words="english")
    tfidf_matrix = tfidf.fit_transform(descriptions)
    similarity = cosine_similarity(tfidf_matrix)

    product_index = [p.id for p in products].index(product_id)
    sim_scores = list(enumerate(similarity[product_index]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    recommended_ids = [products[i[0]].id for i in sim_scores[1:4]]
    recommended = [p for p in products if p.id in recommended_ids]

    return templates.TemplateResponse(
        "product_detail.html",
        {"request": request, "product": product, "recommended": recommended}
    )


@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return templates.TemplateResponse("admin.html", {"request": request, "products": products})


@app.post("/admin/add")
def add_product(
    name: str = Form(...),
    category: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    image: str = Form(...),
    db: Session = Depends(get_db)
):
    product = Product(name=name, category=category, description=description, price=price, image=image)
    db.add(product)
    db.commit()
    return RedirectResponse("/admin", status_code=303)


@app.get("/admin/delete/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product:
        db.delete(product)
        db.commit()
    return RedirectResponse("/admin", status_code=303)
