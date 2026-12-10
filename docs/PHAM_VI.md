# Pham vi NomNom API 1.0 (MVP)

## Da co
- FastAPI HTTP API khong can giao dien.
- SQLite 3 bang `recipes`, `ingredients`, `recipe_ingredients` co PK/FK.
- CRUD cong thuc, them/xem nguyen lieu, tim kiem theo ten, phan trang.
- API goi y mon theo danh sach ten nguyen lieu, sap xep theo % trung khop.
- HTTP 404/409/422, test endpoint va ket noi SQL.
- Du lieu mau de demo.

## Chua co / khong nam trong MVP
- Dang nhap, phan quyen, production security, deployment cong khai.
- Cap nhat/xoa nguyen lieu doc lap; chi cap nhat qua cong thuc.
- Phan loai mon, dinh luong, don vi nguyen lieu, thay the nguyen lieu.
- Pagination metadata/count, full text search, performance optimize.
- AI/ML tu hoc: hien tai la thuat toan quy tac trong Python.

## Demo de bao ve
1. Chay `python -m scripts.seed` tao du lieu.
2. Khoi dong API, vao `/docs` va goi GET `/recipes`.
3. Thu POST `/recipes`, GET `/recipes/{id}`, PUT, DELETE.
4. POST `/recommendations` voi `thịt bò`, `cà rốt`, `khoai tây`.
5. Gioi thieu SQL schema va ket qua `python -m pytest -q`.
