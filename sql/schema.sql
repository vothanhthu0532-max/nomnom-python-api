-- =====================================================
-- CƠ SỞ DỮ LIỆU NOMNOM (SQLite)
-- Gồm 8 bảng:
--   users, tokens               -> người dùng và đăng nhập
--   categories                  -> danh mục món ăn
--   ingredients                 -> nguyên liệu
--   recipes, recipe_ingredients -> công thức và nguyên liệu của công thức
--   favorites, reviews          -> món yêu thích và đánh giá
-- =====================================================

PRAGMA foreign_keys = ON;

-- 1. Người dùng: role chỉ có 2 giá trị 'admin' hoặc 'user'
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('admin', 'user')),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 2. Token đăng nhập: mỗi lần đăng nhập tạo 1 token, đăng xuất thì xóa
CREATE TABLE IF NOT EXISTS tokens (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 3. Danh mục món ăn: Món xào, Món canh, ...
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT ''
);

-- 4. Nguyên liệu: type dùng để lọc và để tính điểm gợi ý
--    (gia vị được tính ít điểm hơn nguyên liệu chính)
CREATE TABLE IF NOT EXISTS ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL DEFAULT 'khác'
        CHECK (type IN ('đạm', 'tinh bột', 'rau củ', 'trái cây', 'gia vị', 'khác'))
);

-- 5. Công thức nấu ăn
CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    instructions TEXT NOT NULL DEFAULT '',
    cooking_time INTEGER NOT NULL DEFAULT 0 CHECK (cooking_time >= 0),
    servings INTEGER NOT NULL DEFAULT 1 CHECK (servings >= 1),
    difficulty TEXT NOT NULL DEFAULT 'dễ' CHECK (difficulty IN ('dễ', 'trung bình', 'khó')),
    region TEXT NOT NULL DEFAULT 'khác' CHECK (region IN ('bắc', 'trung', 'nam', 'khác')),
    category_id INTEGER,
    created_by INTEGER,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- 6. Bảng nối công thức - nguyên liệu (quan hệ nhiều - nhiều)
--    quantity là định lượng dạng chữ, ví dụ: "300g", "2 quả"
CREATE TABLE IF NOT EXISTS recipe_ingredients (
    recipe_id INTEGER NOT NULL,
    ingredient_id INTEGER NOT NULL,
    quantity TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (recipe_id, ingredient_id),
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
    FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE RESTRICT
);

-- 7. Món yêu thích của từng người dùng
CREATE TABLE IF NOT EXISTS favorites (
    user_id INTEGER NOT NULL,
    recipe_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    PRIMARY KEY (user_id, recipe_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
);

-- 8. Đánh giá: mỗi người chỉ đánh giá 1 món 1 lần, điểm từ 1 đến 5
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    recipe_id INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (user_id, recipe_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
);

-- Chỉ mục giúp tìm nhanh hơn
CREATE INDEX IF NOT EXISTS idx_recipe_ingredients_ingredient ON recipe_ingredients(ingredient_id);
CREATE INDEX IF NOT EXISTS idx_recipes_category ON recipes(category_id);
CREATE INDEX IF NOT EXISTS idx_reviews_recipe ON reviews(recipe_id);
