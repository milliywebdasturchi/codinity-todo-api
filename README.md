# Todo REST API

CRUD, validatsiya va testlari bor kichik Todo API (Django + Django REST Framework).
A small Todo API with CRUD, validation and tests (Django + Django REST Framework).

---

## O'zbekcha

### Imkoniyatlar
- Todo yaratish, ro'yxatini olish, bittasini ko'rish, yangilash (PUT/PATCH) va o'chirish
- Validatsiya: `title` majburiy, bo'sh yoki faqat bo'sh joydan iborat bo'lishi mumkin emas, ko'pi bilan 200 belgi
- `?completed=true|false` bo'yicha filtrlash, sahifalash (20 tadan)
- CRUD va validatsiyani qamrab olgan 18 ta test

### Docker bilan ishga tushirish
```bash
docker compose up --build
```
API manzili: http://localhost:8000/api/todos/

### Dockersiz ishga tushirish
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Testlarni ishga tushirish
```bash
python manage.py test
# yoki Docker ichida:
docker compose run --rm api python manage.py test
```

---

## English

### Features
- Create, list, retrieve, update (PUT/PATCH) and delete todos
- Validation: `title` is required, cannot be blank or whitespace only, max 200 characters
- Filter with `?completed=true|false`, page-number pagination (20 per page)
- 18 tests covering CRUD and validation

### Run with Docker
```bash
docker compose up --build
```
The API is at http://localhost:8000/api/todos/

### Run without Docker
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Run the tests
```bash
python manage.py test
# or inside Docker:
docker compose run --rm api python manage.py test
```

---

## API

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/todos/` | List todos (`?completed=true\|false`, `?page=N`) |
| POST | `/api/todos/` | Create a todo |
| GET | `/api/todos/{id}/` | Retrieve a todo |
| PUT | `/api/todos/{id}/` | Replace a todo |
| PATCH | `/api/todos/{id}/` | Partially update a todo |
| DELETE | `/api/todos/{id}/` | Delete a todo |

### Todo fields

| Field | Type | Notes |
|-------|------|-------|
| `id` | integer | read-only |
| `title` | string | required, 1–200 chars, trimmed |
| `description` | string | optional, default `""` |
| `completed` | boolean | optional, default `false` |
| `created_at` | datetime | read-only |
| `updated_at` | datetime | read-only |

### Example

```bash
curl -X POST http://localhost:8000/api/todos/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy milk", "description": "2 litres"}'
```

```json
{
  "id": 1,
  "title": "Buy milk",
  "description": "2 litres",
  "completed": false,
  "created_at": "2026-12-11T19:30:00Z",
  "updated_at": "2026-12-11T19:30:00Z"
}
```

Validation error (`400 Bad Request`):

```json
{ "title": ["This field may not be blank."] }
```

## Project structure

```
config/          Django settings and root URLs
todos/
  models.py      Todo model
  serializers.py Validation
  views.py       TodoViewSet (CRUD + filter)
  urls.py        Router
  tests/         API tests
Dockerfile
docker-compose.yml
```
