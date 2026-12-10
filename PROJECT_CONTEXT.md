# PROJECT CONTEXT — DevOps Links & Docs

## Mục tiêu dự án
Web app nhỏ để quản lý link và tài liệu DevOps (thêm / tìm / lọc theo danh mục / xoá).
Mục đích chính là **làm bài tập hạ tầng**: tự tay deploy lên server Ubuntu thật,
sau đó đóng gói Docker và dựng CI/CD. Bản thân app cố ý đơn giản, phần việc
chính của các bước tiếp theo nằm ở hạ tầng, không phải ở code app.

## Stack
- Backend: Python 3.10+, FastAPI, SQLAlchemy 2.0, psycopg2-binary, pydantic-settings
- Frontend: HTML/CSS/JS thuần (không build step), FastAPI phục vụ file tĩnh
- Database: PostgreSQL

## Cấu trúc thư mục
```
devops-links/
├── app/
│   ├── __init__.py
│   ├── config.py      # đọc cấu hình từ .env (pydantic-settings)
│   ├── database.py    # engine, session, Base
│   ├── models.py      # bảng resources
│   ├── schemas.py     # validate request/response
│   └── main.py        # routes, /health, phục vụ frontend
├── static/            # index.html, app.js, style.css
├── .env.example       # mẫu biến môi trường (.env thật KHÔNG commit)
├── .gitignore
├── requirements.txt
└── PROJECT_CONTEXT.md
```

## Port
- App (uvicorn): **8000** (đổi qua `APP_PORT`)
- PostgreSQL: **5432** (chỉ nên truy cập nội bộ, không mở ra Internet)

## Biến môi trường (.env)
| Biến | Ý nghĩa | Mặc định |
|---|---|---|
| POSTGRES_HOST | host DB (Docker Compose: dùng tên service, vd `db`) | localhost |
| POSTGRES_PORT | port DB | 5432 |
| POSTGRES_DB | tên database | (bắt buộc) |
| POSTGRES_USER | user DB | (bắt buộc) |
| POSTGRES_PASSWORD | mật khẩu DB | (bắt buộc) |
| APP_HOST | địa chỉ bind khi chạy `python -m app.main` | 0.0.0.0 |
| APP_PORT | port app khi chạy `python -m app.main` | 8000 |

Lưu ý: biến môi trường thật của OS/container **ưu tiên hơn** file `.env`,
nên khi lên Docker/CI có thể truyền biến trực tiếp, không cần file `.env`.

## Endpoints
- `GET /health` → 200 `{"status":"ok","database":"connected"}`; 503 nếu mất kết nối DB (dùng cho healthcheck)
- `GET /api/resources?q=&category=` — danh sách, có tìm kiếm/lọc
- `POST /api/resources` — tạo mới (title, url, category?, description?)
- `DELETE /api/resources/{id}` — xoá
- `GET /api/categories` — danh sách danh mục đang có
- `GET /` — giao diện web; `GET /docs` — Swagger UI

## Cách chạy (không Docker)
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # rồi sửa giá trị
python -m app.main     # hoặc: uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Bảng được tự tạo khi app khởi động (`create_all`, chưa dùng migration).
Nếu không kết nối được DB sau ~20 giây, app thoát với lỗi (fail fast) → cần
restart policy (systemd `Restart=on-failure` / Docker `restart: unless-stopped`).

## Trạng thái hiện tại
- [x] Code backend + frontend đã viết xong
- [ ] Chưa chạy thử và chưa deploy lên server Ubuntu
- [ ] Chưa có Dockerfile / docker-compose
- [ ] Chưa có CI/CD, reverse proxy (Nginx), HTTPS, systemd service
- [ ] Chưa có test tự động, chưa có migration (Alembic)
- [ ] `requirements.txt` đang dùng cận dưới (>=), nên pin phiên bản sau khi chạy ổn (`pip freeze`)

## Việc tiếp theo (gợi ý)
1. Cài PostgreSQL + Python trên Ubuntu, tạo user/database, chạy thử app
2. Chạy app bằng systemd service, đặt Nginx phía trước, bật ufw
3. Viết Dockerfile + docker-compose (app + postgres + volume)
4. Dựng CI/CD (lint → build image → push registry → deploy)

## Lưu ý cho AI/người đọc tiếp
- Không commit `.env`. Không hardcode mật khẩu.
- Khi đóng Docker: `POSTGRES_HOST` phải là tên service DB, không phải `localhost`.
- App đọc đường dẫn `.env` tuyệt đối từ thư mục gốc dự án; nếu file không có, vẫn chạy bằng biến môi trường.