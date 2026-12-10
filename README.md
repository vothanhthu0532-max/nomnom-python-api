# NomNom API - Python FastAPI + SQLite

**De tai:** Xay dung he thong RESTful API quan ly va goi y cong thuc nau an dua tren nguyen lieu.

Day la **MVP**, khong can frontend. Python xu ly API, SQLite luu du lieu va Python tinh ty le trung khop nguyen lieu. Phien ban nay khong co dang nhap, khong phan quyen; chi dung de phat trien/demo local, khong mo public khi chua co bao mat.

## Cai dat tren Windows (PowerShell)

Yeu cau Python 3.10+ va VS Code.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m scripts.seed
python -m uvicorn app.main:app --reload
```

Neu PowerShell chan Activate.ps1, co the bo buoc activate va dung `.\.venv\Scripts\python.exe -m pip ...`, `.\.venv\Scripts\python.exe -m scripts.seed`, `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.

Mo **http://127.0.0.1:8000/docs** de thu API va **http://127.0.0.1:8000/health** de kiem tra.

## API

| Method | Endpoint | Y nghia |
|---|---|---|
| GET | `/health` | Kiem tra server |
| GET | `/ingredients` | Danh sach nguyen lieu |
| POST | `/ingredients` | Tao nguyen lieu |
| GET | `/recipes?search=bo&limit=10&offset=0` | Danh sach / tim kiem / phan trang |
| GET | `/recipes/{id}` | Chi tiet |
| POST | `/recipes` | Them cong thuc |
| PUT | `/recipes/{id}` | Cap nhat cong thuc |
| DELETE | `/recipes/{id}` | Xoa cong thuc |
| POST | `/recommendations?limit=10` | Goi y theo nguyen lieu |

Request demo `/recommendations`:

```json
{"ingredients": ["thịt bò", "cà rốt", "khoai tây"]}
```

Ket qua tra ve phan tram trung khop, nguyen lieu da co va con thieu. Thuat toan MVP dem ten nguyen lieu, **khong tinh dinh luong, gia vi chinh/phu hay thay the nguyen lieu**; khong phai AI/ML.

Request demo `POST /recipes`:

```json
{
  "name": "Canh cà rốt",
  "description": "Canh đơn giản",
  "cooking_time": 20,
  "instructions": "Luộc chín rau củ",
  "ingredients": ["cà rốt", "muối"]
}
```

## Kiem thu

```powershell
python -m pytest -q
```

## Cau truc

- `app/main.py`: FastAPI routes, HTTP validation, SQL CRUD
- `app/database.py`: ket noi SQLite, tao schema
- `app/schemas.py`: Pydantic input validation
- `app/recommender.py`: thuat toan xep hang theo nguyen lieu
- `sql/schema.sql`: thiet ke 3 bang quan he
- `scripts/seed.py`: tao 5 cong thuc mau
- `tests/test_api.py`: test HTTP + SQLite voi DB tam
- `docs/PHAM_VI.md`: pham vi va cac viec can lam tiep

**Luu y:** SQLite trong `data/nomnom.db` duoc tao tai may khi chay seed/server, file `.db` khong dua len GitHub. Dung `python -m scripts.seed` de tao du lieu mau. Khong dua API len Internet neu chua co auth va bao mat.
