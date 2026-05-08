# IntelliForum

AI-Based Personalized Reddit-Like Q&A Community Platform built with Flask, JWT auth, Bcrypt, PyMongo, MongoDB, Tailwind CSS, and local ML logic.

## Features

- Username/email signup and login with bcrypt password hashing.
- JWT access and refresh tokens using `Flask-JWT-Extended`.
- Roles: `user`, `moderator`, and `admin`.
- Communities/subs with join, leave, rating, tags, category, and AI topic labels.
- Questions with AI tags, topic classification, difficulty detection, summary, duplicate candidates, voting, ratings, views, and status moderation.
- Nested comments/answers with quality score, toxicity score, summary, voting, ratings, and best-answer support.
- Personalized feed using interest similarity, popularity, ratings, recency, joined-sub bonus, and comment activity.
- Keyword, tag, sub, user, and semantic-style search using a local hashing embedding fallback.
- Activity tracking in `user_events` to update each user interest profile.
- Admin moderation dashboard for flagged, hidden, duplicate, toxic, and low-quality content.
- MongoDB indexes and JSON-schema style validators where supported.
- Demo seed data and pytest coverage.

## Project Structure

```text
intelliforum/
  app/
    auth/ users/ subs/ questions/ comments/ ratings/ votes/ search/ ai/ admin/
    templates/
    static/
    utils/
  scripts/
  tests/
  requirements.txt
  run.py
  .env.example
  Dockerfile
```

## Manual Setup

### Step 1: Clone project

```bash
git clone <repo-url>
cd intelliforum
```

### Step 2: Create virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

`sentence-transformers` is listed for optional richer embeddings. The app defaults to a fast local `HashingVectorizer` fallback unless `ENABLE_SENTENCE_TRANSFORMERS=true` is set.

### Step 4: Start MongoDB

Local MongoDB:

```bash
mongod
```

Or use MongoDB Atlas and update `MONGO_URI` in `.env`.

### Step 5: Create `.env` file

```bash
cp .env.example .env
```

Then update:

```text
SECRET_KEY
JWT_SECRET_KEY
MONGO_URI
CORS_ORIGINS
```

For local Flask pages, this is enough:

```text
CORS_ORIGINS=http://127.0.0.1:5000,http://localhost:5000
```

For deployment, set it to the exact public frontend/app URL, for example:

```text
CORS_ORIGINS=https://your-intelliforum-app.onrender.com
```

### Step 6: Create indexes

```bash
python scripts/create_indexes.py
```

### Step 7: Seed demo data

```bash
python scripts/seed_demo_data.py
```

### Step 8: Run Flask app

```bash
python run.py
```

### Step 9: Open app

```text
http://127.0.0.1:5000
```

### Step 10: Run tests

```bash
pytest
```

## Demo Accounts

| User | Email | Password | Role |
| --- | --- | --- | --- |
| `admin` | `admin@intelliforum.com` | `Admin@123` | admin |
| `ml_student` | `ml@student.com` | `Test@123` | user |
| `web_dev` | `web@developer.com` | `Test@123` | user |
| `cyber_learner` | `cyber@learner.com` | `Test@123` | user |
| `finance_beginner` | `finance@beginner.com` | `Test@123` | user |

Expected demo behavior:

- `ml_student` sees recommendation-system and ML content first.
- `web_dev` sees Flask, JWT, MongoDB, and backend content first.
- `cyber_learner` sees JWT security and localStorage security content first.
- `finance_beginner` sees capital-market and finance content first.
- `admin` can open `/admin` to review toxic/low-quality comments and duplicate JWT questions.

## Useful API Routes

Auth:

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh
GET  /api/auth/me
POST /api/auth/logout
```

Questions:

```text
POST /api/questions
GET  /api/questions/feed
GET  /api/questions/trending
GET  /api/questions/<question_id>
POST /api/questions/<question_id>/vote
POST /api/questions/<question_id>/rate
GET  /api/questions/<question_id>/similar
```

Search and AI:

```text
GET  /api/search?q=token login security
GET  /api/search/semantic?q=capital market
POST /api/ai/analyze-question
POST /api/ai/check-duplicate
GET  /api/ai/trending-topics
```

## Production Notes

- Use strong random values for `SECRET_KEY` and `JWT_SECRET_KEY`.
- Use MongoDB Atlas or a managed MongoDB instance for production.
- Run behind HTTPS.
- Set CORS origins explicitly with `CORS_ORIGINS`.
- Prefer a persistent rate-limit backend, for example Redis, via `RATELIMIT_STORAGE_URI`.
- Store JWTs in HTTP-only cookies for hardened browser production. This demo frontend uses Authorization Bearer tokens in localStorage for clarity.
- Run with Gunicorn on Linux:

```bash
gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 2
```

Render/Railway:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 2`
- Add environment variables from `.env.example`.
- Use MongoDB Atlas for `MONGO_URI`.
- Run `python scripts/create_indexes.py` and `python scripts/seed_demo_data.py` once from a shell/job.

VPS:

- Install Python, MongoDB or configure Atlas, and Nginx.
- Use systemd to run Gunicorn.
- Proxy Nginx to Gunicorn and terminate TLS with Certbot.

## Search Demo Queries

```text
token login security
capital market
recommend posts based on interest
```

These should return the JWT Flask questions, the capital-market finance question, and the recommendation-system question respectively after seeding.
