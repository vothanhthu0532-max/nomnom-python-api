"""NomNom REST API - FastAPI + sqlite3 + Python ingredient recommendation."""
from contextlib import asynccontextmanager
import sqlite3
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status

from app.database import get_db, init_db
from app.recommender import normalize_name, rank_recipes
from app.schemas import IngredientCreate, RecipeWrite, RecommendRequest


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="NomNom Recipe API",
    description="RESTful API quan ly va goi y cong thuc nau an theo nguyen lieu",
    version="1.0.0",
    lifespan=lifespan,
)
DB = Annotated[sqlite3.Connection, Depends(get_db)]


def cleaned_ingredients(names: list[str]) -> list[str]:
    cleaned = list(dict.fromkeys(normalize_name(name) for name in names))
    if not cleaned or any(not name for name in cleaned):
        raise HTTPException(422, "Danh sach nguyen lieu khong duoc chua ten rong")
    if any(len(name) > 100 for name in cleaned):
        raise HTTPException(422, "Ten nguyen lieu khong duoc qua 100 ky tu")
    return cleaned


def require_name(name: str) -> str:
    name = " ".join(name.strip().split())
    if not name:
        raise HTTPException(422, "Ten khong duoc rong")
    return name


def fetch_recipe(conn: sqlite3.Connection, recipe_id: int) -> dict:
    row = conn.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Khong tim thay cong thuc")
    ingredients = conn.execute(
        """SELECT i.name FROM ingredients i
           JOIN recipe_ingredients ri ON i.id = ri.ingredient_id
           WHERE ri.recipe_id = ? ORDER BY i.name""",
        (recipe_id,),
    ).fetchall()
    return {**dict(row), "ingredients": [r["name"] for r in ingredients]}


def save_ingredients(conn: sqlite3.Connection, recipe_id: int, names: list[str]) -> None:
    conn.execute("DELETE FROM recipe_ingredients WHERE recipe_id = ?", (recipe_id,))
    for name in names:
        conn.execute("INSERT OR IGNORE INTO ingredients(name) VALUES (?)", (name,))
        ingredient_id = conn.execute("SELECT id FROM ingredients WHERE name = ?", (name,)).fetchone()["id"]
        conn.execute(
            "INSERT INTO recipe_ingredients(recipe_id, ingredient_id) VALUES (?, ?)",
            (recipe_id, ingredient_id),
        )


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "service": "nomnom-api"}


@app.get("/ingredients", tags=["Ingredients"])
def list_ingredients(db: DB):
    return [dict(r) for r in db.execute("SELECT * FROM ingredients ORDER BY name").fetchall()]


@app.post("/ingredients", status_code=status.HTTP_201_CREATED, tags=["Ingredients"])
def create_ingredient(body: IngredientCreate, db: DB):
    name = normalize_name(body.name)
    if not name:
        raise HTTPException(422, "Ten nguyen lieu khong duoc rong")
    try:
        with db:
            cursor = db.execute("INSERT INTO ingredients(name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Nguyen lieu da ton tai") from None
    return {"id": cursor.lastrowid, "name": name}


@app.get("/recipes", tags=["Recipes"])
def list_recipes(db: DB, search: str = "", offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    rows = db.execute(
        "SELECT id FROM recipes WHERE name LIKE ? ORDER BY id LIMIT ? OFFSET ?",
        (f"%{search.strip()}%", limit, offset),
    ).fetchall()
    return [fetch_recipe(db, r["id"]) for r in rows]


@app.get("/recipes/{recipe_id}", tags=["Recipes"])
def get_recipe(recipe_id: int, db: DB):
    return fetch_recipe(db, recipe_id)


@app.post("/recipes", status_code=status.HTTP_201_CREATED, tags=["Recipes"])
def create_recipe(body: RecipeWrite, db: DB):
    name = require_name(body.name)
    ingredients = cleaned_ingredients(body.ingredients)
    with db:
        cur = db.execute(
            "INSERT INTO recipes(name, description, cooking_time, instructions) VALUES (?, ?, ?, ?)",
            (name, body.description, body.cooking_time, body.instructions),
        )
        save_ingredients(db, cur.lastrowid, ingredients)
    return fetch_recipe(db, cur.lastrowid)


@app.put("/recipes/{recipe_id}", tags=["Recipes"])
def update_recipe(recipe_id: int, body: RecipeWrite, db: DB):
    fetch_recipe(db, recipe_id)
    name = require_name(body.name)
    ingredients = cleaned_ingredients(body.ingredients)
    with db:
        db.execute(
            "UPDATE recipes SET name = ?, description = ?, cooking_time = ?, instructions = ? WHERE id = ?",
            (name, body.description, body.cooking_time, body.instructions, recipe_id),
        )
        save_ingredients(db, recipe_id, ingredients)
    return fetch_recipe(db, recipe_id)


@app.delete("/recipes/{recipe_id}", tags=["Recipes"])
def delete_recipe(recipe_id: int, db: DB):
    fetch_recipe(db, recipe_id)
    with db:
        db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    return {"message": "Da xoa cong thuc", "id": recipe_id}


@app.post("/recommendations", tags=["Recommendations"])
def recommend(body: RecommendRequest, db: DB, limit: int = Query(10, ge=1, le=100)):
    available = cleaned_ingredients(body.ingredients)
    ids = db.execute("SELECT id FROM recipes ORDER BY id").fetchall()
    recipes = [fetch_recipe(db, row["id"]) for row in ids]
    ranked = rank_recipes(recipes, available)
    return {"available_ingredients": available, "total_matches": len(ranked), "suggestions": ranked[:limit]}
