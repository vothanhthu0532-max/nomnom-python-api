"""Seed sample Vietnamese recipes; safe to rerun without duplicating names."""
from app.database import connect_db, init_db
from app.recommender import normalize_name

SAMPLE_RECIPES = [
    ("Bò hầm rau củ", "Món bò hầm đơn giản", 90, "Sơ chế, xào thịt bò, thêm rau củ và hầm chín.", ["thịt bò", "cà rốt", "khoai tây", "hành tây"]),
    ("Trứng chiên cà chua", "Món ăn nhanh", 15, "Đánh trứng, xào cà chua rồi chiên cùng trứng.", ["trứng", "cà chua", "hành lá"]),
    ("Canh rau muống", "Canh rau", 20, "Rửa rau, đun nước rồi cho rau vào nấu.", ["rau muống", "muối"]),
    ("Bò xào hành tây", "Món xào", 25, "Ướp và xào nhanh thịt bò với hành tây.", ["thịt bò", "hành tây", "tỏi"]),
    ("Khoai tây xào cà rốt", "Món rau củ", 20, "Thái lát và xào chín rau củ.", ["khoai tây", "cà rốt", "tỏi"]),
]


def seed():
    init_db()
    db = connect_db()
    try:
        with db:
            for name, desc, minutes, instructions, ingredients in SAMPLE_RECIPES:
                existing = db.execute("SELECT id FROM recipes WHERE name = ?", (name,)).fetchone()
                if existing:
                    continue
                cur = db.execute(
                    "INSERT INTO recipes(name,description,cooking_time,instructions) VALUES (?,?,?,?)",
                    (name, desc, minutes, instructions),
                )
                for ingredient in ingredients:
                    norm = normalize_name(ingredient)
                    db.execute("INSERT OR IGNORE INTO ingredients(name) VALUES (?)", (norm,))
                    ing_id = db.execute("SELECT id FROM ingredients WHERE name = ?", (norm,)).fetchone()["id"]
                    db.execute("INSERT INTO recipe_ingredients(recipe_id,ingredient_id) VALUES (?,?)", (cur.lastrowid, ing_id))
    finally:
        db.close()
    print("Da tao du lieu mau trong data/nomnom.db")


if __name__ == "__main__":
    seed()
