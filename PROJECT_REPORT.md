# IntelliForum Project Report

Formal and practical project documentation for the IntelliForum application.

## 1. Title Page

| Item | Details |
| --- | --- |
| Project Title | IntelliForum |
| Project Type | AI-Based Personalized Reddit-Like Q&A Community Platform |
| Domain | Web application, community discussion, AI-assisted content discovery |
| Backend Framework | Flask |
| Database | MongoDB |
| Frontend | Jinja templates, Tailwind-oriented styling, JavaScript |
| Authentication | JWT with bcrypt password hashing |
| AI/NLP Approach | Local rule-based NLP, hashing embeddings, optional sentence-transformers |
| Report Type | Formal project report with implementation, testing, and sample I/O |

## 2. Abstract

IntelliForum is a Flask-based community question-and-answer platform inspired by Reddit-style communities. It allows users to register, log in, create communities, post questions, answer questions, vote, rate content, search discussions, and receive a personalized feed. The system includes local AI features for topic classification, automatic tag generation, difficulty detection, summaries, duplicate question detection, semantic-style search, recommendation scoring, and comment moderation.

The project uses MongoDB as a flexible document database for users, communities, questions, comments, votes, ratings, user events, and search logs. Authentication is handled using JWT access and refresh tokens, while passwords are stored securely using bcrypt hashes. The platform is practical for academic demonstration, prototype deployment, and further extension into a full production-grade discussion system.

## 3. Introduction

Online learning and discussion platforms often contain repeated questions, unorganized conversations, low-quality answers, and content that does not match a user's interests. IntelliForum addresses these issues by combining a Q&A community model with lightweight AI-assisted organization and personalization.

Instead of presenting every user with the same feed, IntelliForum tracks user interactions and builds an interest profile. This profile helps rank questions using topic similarity, content popularity, rating score, recency, joined community membership, and comment activity. The system also helps moderators by flagging toxic or low-quality comments.

## 4. Problem Statement

Traditional forum systems usually rely on manual tagging, chronological feeds, and simple keyword search. This creates the following problems:

- Users may not find questions relevant to their interests.
- Duplicate questions can increase clutter.
- Poor-quality or toxic answers can reduce trust.
- Manual moderation is time-consuming.
- Search results may miss relevant content if exact keywords are not used.
- New users may not know which communities to join.

IntelliForum proposes a practical solution by integrating AI-assisted tagging, duplicate checks, moderation support, semantic-style search, and personalized recommendations into a community Q&A platform.

## 5. Objectives

- Provide secure user registration and login.
- Support roles such as user, moderator, and admin.
- Allow users to create and join topic-based communities.
- Allow users to post questions with tags and detailed descriptions.
- Generate AI tags, topic labels, summaries, difficulty level, and duplicate candidates.
- Allow comments, nested replies, best-answer marking, votes, and ratings.
- Create a personalized feed based on user interest and activity.
- Provide keyword and semantic-style search.
- Track user events to update interest profiles.
- Provide an admin moderation dashboard for flagged or hidden content.
- Provide demo data and automated tests for validation.

## 6. Scope

### 6.1 In Scope

- Web pages rendered by Flask templates.
- REST-style JSON APIs for authentication, users, subs, questions, comments, votes, ratings, search, AI, and admin moderation.
- MongoDB persistence.
- Local AI logic for classification, tagging, summarization, moderation, embeddings, search, duplicate detection, and recommendations.
- Demo user accounts and seeded content.
- Pytest-based backend test coverage.
- Docker/Gunicorn deployment support.

### 6.2 Out of Scope

- Real-time chat or live notifications.
- Full collaborative filtering based on similar users.
- Payment, subscriptions, or monetization.
- Production-grade frontend framework such as React or Vue.
- External LLM API integration.
- Full audit-log and compliance reporting.

## 7. Proposed System

The proposed system is a modular Flask application. Each major feature is organized into a blueprint and service layer. API routes handle HTTP requests, while service modules perform validation, database access, scoring, and enrichment.

The system automatically analyzes user-generated content at creation time. For questions, it classifies topic, generates tags, detects difficulty, summarizes the body, embeds the text, and checks for duplicate candidates. For comments, it computes toxicity and quality scores and marks suspicious content as flagged or hidden.

## 8. Target Users

| User Type | Description | Key Capabilities |
| --- | --- | --- |
| Guest | Unauthenticated visitor | View public pages, list questions, view search results |
| Registered User | Standard platform member | Create subs, ask questions, comment, vote, rate, join communities |
| Moderator | Trusted reviewer | Review and manage flagged content |
| Admin | Platform administrator | Full moderation access and dashboard review |

## 9. Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Backend | Flask | Web framework and API routing |
| Authentication | Flask-JWT-Extended | Access and refresh token authentication |
| Password Security | Flask-Bcrypt | Password hashing and verification |
| Database | MongoDB with PyMongo | Document storage |
| Testing Database | mongomock | In-memory MongoDB-style testing |
| Rate Limiting | Flask-Limiter | Basic API abuse protection |
| CORS | Flask-CORS | Cross-origin API support |
| AI/NLP | scikit-learn, numpy, optional sentence-transformers | Embeddings and similarity |
| Testing | pytest | Automated backend validation |
| Deployment | Docker, Gunicorn | Containerized and production server execution |

## 10. System Requirements

### 10.1 Hardware Requirements

| Component | Minimum Recommended |
| --- | --- |
| Processor | Dual-core CPU |
| RAM | 4 GB |
| Disk Space | 1 GB for source, dependencies, and demo data |
| Network | Required for MongoDB Atlas or remote deployment |

### 10.2 Software Requirements

| Software | Version/Notes |
| --- | --- |
| Python | 3.12 recommended |
| MongoDB | Local MongoDB or MongoDB Atlas |
| pip | Python package manager |
| Git | Optional, for cloning/version control |
| Docker | Optional, for container deployment |

## 11. System Architecture

```text
                  +-----------------------------+
                  | Browser / Web Client        |
                  | Jinja pages + static JS     |
                  +--------------+--------------+
                                 |
                                 v
                  +-----------------------------+
                  | Flask Application           |
                  | app:create_app()            |
                  +--------------+--------------+
                                 |
       +-------------------------+-------------------------+
       |                         |                         |
       v                         v                         v
+--------------+          +--------------+          +--------------+
| API Routes   |          | Web Routes   |          | Error/JWT    |
| Blueprints   |          | Templates    |          | Middleware   |
+------+-------+          +------+-------+          +------+-------+
       |                         |                         |
       v                         v                         v
+---------------------------------------------------------------+
| Service Layer                                                  |
| auth, users, subs, questions, comments, votes, ratings, search |
+-----------------------------+---------------------------------+
                              |
                              v
+---------------------------------------------------------------+
| AI/NLP Layer                                                   |
| topic classification, tags, summaries, toxicity, embeddings,   |
| duplicate detection, recommendations                           |
+-----------------------------+---------------------------------+
                              |
                              v
+---------------------------------------------------------------+
| MongoDB                                                        |
| users, subs, questions, comments, votes, ratings, events, logs |
+---------------------------------------------------------------+
```

## 12. Project Structure

```text
IntelliForum/
  app/
    admin/              Admin moderation routes and services
    ai/                 NLP, embeddings, recommendations, moderation
    auth/               Registration, login, JWT handling
    comments/           Answers, replies, best answer, moderation scores
    questions/          Question CRUD, feed, duplicate detection
    ratings/            Generic rating service
    search/             Keyword and semantic-style search
    subs/               Communities/subs
    users/              Profiles, activity, interests
    utils/              Responses, validators, decorators, datetime
    static/             CSS and JavaScript
    templates/          HTML templates
    __init__.py         Flask app factory and blueprint registration
    config.py           Environment-based configuration
    extensions.py       Mongo, bcrypt, JWT, CORS, limiter extensions
    web.py              Browser page routes
  scripts/
    create_indexes.py   MongoDB indexes and validators
    seed_demo_data.py   Demo users, subs, questions, comments, votes
  tests/
    test_auth.py
    test_questions.py
    test_comments.py
    test_ratings_votes.py
    test_recommendations.py
    test_search.py
    conftest.py
  README.md
  requirements.txt
  Dockerfile
  run.py
```

## 13. Functional Requirements

| ID | Requirement | Description |
| --- | --- | --- |
| FR-01 | User Registration | Users can create accounts with username, email, password, and interests. |
| FR-02 | User Login | Users can log in with username/email and password. |
| FR-03 | JWT Authentication | Protected endpoints require a valid Bearer token. |
| FR-04 | Role Authorization | Admin and moderator endpoints require elevated roles. |
| FR-05 | Create Community | Users can create subs with name, description, tags, and category. |
| FR-06 | Join/Leave Community | Users can join or leave topic-based subs. |
| FR-07 | Create Question | Users can post questions inside a sub. |
| FR-08 | AI Question Analysis | Questions receive AI tags, topic, difficulty, summary, embeddings, and duplicate checks. |
| FR-09 | Question Feed | Users can browse latest, top, trending, and personalized feeds. |
| FR-10 | Commenting | Users can post answers and nested replies. |
| FR-11 | AI Comment Review | Comments receive quality and toxicity scores. |
| FR-12 | Voting | Users can upvote or downvote questions and comments. |
| FR-13 | Rating | Users can rate questions, comments, and subs from 1 to 5. |
| FR-14 | Best Answer | Question owners can mark an answer as best. |
| FR-15 | Search | Users can perform keyword, sub, user, and semantic-style search. |
| FR-16 | Recommendations | Users receive personalized questions and recommended subs. |
| FR-17 | Moderation | Admins/moderators can review, hide, restore, or remove content. |
| FR-18 | Testing | Automated tests verify important backend behavior. |

## 14. Non-Functional Requirements

| Category | Requirement |
| --- | --- |
| Security | Passwords must be hashed, protected routes must require JWT, and privileged routes must require role checks. |
| Performance | MongoDB indexes should support common lookup, search, and sort patterns. |
| Usability | Web pages should support common workflows such as login, browsing, asking questions, and moderation. |
| Maintainability | Code should remain modular by feature area using Flask blueprints and service modules. |
| Scalability | Database and app server should support deployment through MongoDB Atlas and Gunicorn. |
| Reliability | Tests should run against isolated mongomock data. |
| Portability | Application should run locally, through Docker, or on common Python hosting platforms. |

## 15. Database Design

### 15.1 Main Collections

| Collection | Purpose |
| --- | --- |
| `users` | Stores accounts, roles, profile data, joined subs, interests, reputation, and activity stats. |
| `subs` | Stores communities with tags, categories, topic labels, moderators, members, and ratings. |
| `questions` | Stores question content, AI metadata, vote/rating counts, duplicate candidates, and status. |
| `comments` | Stores answers, replies, quality scores, toxicity scores, best-answer status, and moderation status. |
| `votes` | Stores one vote per user per question/comment. |
| `ratings` | Stores one rating per user per target item. |
| `user_events` | Stores user actions used to update interests and personalize recommendations. |
| `search_logs` | Stores search queries and whether semantic search was used. |
| `reports` | Reserved for report tracking indexes. |
| `notifications` | Reserved for notification indexes. |
| `saved_posts` | Reserved for saved question indexes. |
| `ai_model_cache` | Reserved for cached AI model outputs. |

### 15.2 Users Collection

Representative document:

```json
{
  "_id": "665f1a1a1111111111111111",
  "username": "ml_student",
  "email": "ml@student.com",
  "password_hash": "<bcrypt-hash>",
  "bio": "Demo account for ml student.",
  "avatar_url": "",
  "role": "user",
  "joined_subs": ["665f1b2b2222222222222222"],
  "interests": ["Machine Learning", "Python", "Data Science"],
  "interest_vector": {
    "Machine Learning": 0.3333,
    "Python": 0.3333,
    "Data Science": 0.3333
  },
  "reputation_score": 0,
  "activity_stats": {
    "posts_count": 0,
    "comments_count": 0,
    "upvotes_given": 0,
    "downvotes_given": 0,
    "subs_joined": 1,
    "reports_made": 0
  },
  "created_at": "2026-05-08T00:00:00+00:00",
  "updated_at": "2026-05-08T00:00:00+00:00"
}
```

### 15.3 Questions Collection

Representative document:

```json
{
  "_id": "665f2c3c3333333333333333",
  "title": "How can a recommendation system show posts based on user interests?",
  "body": "I am creating a Reddit-like platform and want to recommend posts based on user likes, comments, joined communities, and viewed questions.",
  "posted_by": "665f1a1a1111111111111111",
  "sub_id": "665f1b2b2222222222222222",
  "tags": ["Recommendation System", "Machine Learning"],
  "ai_generated_tags": ["Recommendation System", "Machine Learning", "Personalization"],
  "ai_topic": "Machine Learning",
  "ai_difficulty_level": "Advanced",
  "ai_summary": "I am creating a Reddit-like platform and want to recommend posts based on user likes, comments, joined communities, and viewed questions.",
  "embedding_vector": ["<128-dimensional float vector>"],
  "upvotes": 0,
  "downvotes": 0,
  "rating_score": 0.0,
  "total_ratings": 0,
  "views_count": 0,
  "comments_count": 0,
  "is_duplicate_possible": false,
  "duplicate_candidates": [],
  "status": "active",
  "created_at": "2026-05-08T00:00:00+00:00",
  "updated_at": "2026-05-08T00:00:00+00:00"
}
```

### 15.4 Comments Collection

Representative document:

```json
{
  "_id": "665f3d4d4444444444444444",
  "question_id": "665f2c3c3333333333333333",
  "parent_comment_id": null,
  "body": "Start with content-based filtering using tags and text embeddings.",
  "posted_by": "665f1a1a1111111111111111",
  "ai_quality_score": 72,
  "ai_toxicity_score": 0.0,
  "ai_summary": "Start with content-based filtering using tags and text embeddings.",
  "upvotes": 0,
  "downvotes": 0,
  "rating_score": 0.0,
  "total_ratings": 0,
  "is_best_answer": false,
  "status": "active",
  "created_at": "2026-05-08T00:00:00+00:00",
  "updated_at": "2026-05-08T00:00:00+00:00"
}
```

## 16. Indexing and Validation

The script `scripts/create_indexes.py` creates database indexes and applies JSON-schema style validators where supported.

Important indexes include:

- Unique indexes on `users.username` and `users.email`.
- Unique index on `subs.slug`.
- Text index on `subs.name`, `subs.description`, and `subs.tags`.
- Text index on `questions.title`, `questions.body`, `questions.tags`, and `questions.ai_generated_tags`.
- Sort/filter indexes on question topic, status, rating, views, sub, author, and creation date.
- Comment indexes on question, author, parent comment, toxicity score, and status.
- Unique compound indexes for ratings and votes to prevent duplicate user actions on the same target.
- User event indexes for recommendation and activity history.

## 17. Module-Wise Description

### 17.1 Authentication Module

Files:

- `app/auth/routes.py`
- `app/auth/services.py`

Responsibilities:

- Register users.
- Hash passwords with bcrypt.
- Authenticate by username or email.
- Issue JWT access and refresh tokens.
- Return public user profiles without password hashes.
- Support logout by storing token identifiers in an in-memory blocklist.

### 17.2 Users Module

Files:

- `app/users/routes.py`
- `app/users/services.py`

Responsibilities:

- Fetch public user profiles.
- Update bio, avatar, and interests.
- Track user activity events.
- Update activity counters.
- Retrieve interest vectors and activity history.

### 17.3 Subs Module

Files:

- `app/subs/routes.py`
- `app/subs/services.py`

Responsibilities:

- Create communities.
- Generate slugs.
- Classify sub topic labels.
- Join and leave communities.
- List and fetch subs.
- Recommend subs to users.

### 17.4 Questions Module

Files:

- `app/questions/routes.py`
- `app/questions/services.py`

Responsibilities:

- Create, list, retrieve, update, and soft-delete questions.
- Analyze question title/body with AI logic.
- Detect duplicate question candidates.
- Track question views.
- Return personalized feeds through the recommendation service.
- Enrich responses with author and sub details.

### 17.5 Comments Module

Files:

- `app/comments/routes.py`
- `app/comments/services.py`

Responsibilities:

- Add answers and nested replies.
- Calculate quality and toxicity scores.
- Flag or hide questionable comments.
- Build comment trees.
- Edit and soft-delete comments.
- Mark best answers and update reputation.
- Generate discussion summaries.

### 17.6 Votes and Ratings Modules

Files:

- `app/votes/*`
- `app/ratings/*`

Responsibilities:

- Allow one vote per user per question/comment.
- Allow one rating per user per target.
- Update aggregate vote and rating counts.
- Track rating and voting events for recommendations.

### 17.7 Search Module

Files:

- `app/search/routes.py`
- `app/search/services.py`

Responsibilities:

- Search questions by keyword.
- Search subs by name, description, tags, category, or topic.
- Search users by username or bio.
- Run semantic-style question search using embeddings.
- Log search events.

### 17.8 AI Module

Files:

- `app/ai/nlp_service.py`
- `app/ai/embedding_service.py`
- `app/ai/recommendation_service.py`
- `app/ai/moderation_service.py`
- `app/ai/routes.py`

Responsibilities:

- Normalize and tokenize text.
- Classify topics using keyword scores.
- Generate tags from manual tags and detected keywords.
- Detect question difficulty.
- Summarize text.
- Score comment toxicity and answer quality.
- Produce hashing-vector embeddings.
- Compare vectors with cosine similarity.
- Build personalized feeds and recommended subs.
- Identify trending topics.
- Support moderation workflows.

## 18. AI and Recommendation Methodology

### 18.1 Topic Classification

The system stores keyword lists for topics such as Machine Learning, Web Development, Cybersecurity, Finance, Career, Education, Health, Programming, Database, and Cloud Computing. The classifier counts keyword matches in the combined title/body text and selects the strongest topic.

Example:

```text
Input: "How do I secure JWT authentication in Flask?"
Detected topic: Cybersecurity or Web Development, depending on matched keyword score.
```

### 18.2 Automatic Tagging

Manual tags are preserved first. The system then adds tags based on known keyword mappings such as JWT, Flask, MongoDB, Security, Recommendation System, and Capital Market. If fewer than three tags are found, it adds frequent meaningful words from the question.

### 18.3 Difficulty Detection

The difficulty detector uses text hints:

- Beginner: "what is", "basic", "simple", "beginner".
- Intermediate: "implement", "integrate", "optimize", "protect routes".
- Advanced: "architecture", "scaling", "embedding", "recommendation", "performance".

### 18.4 Embeddings and Semantic Similarity

By default, the app uses scikit-learn `HashingVectorizer` with 128 dimensions. If `ENABLE_SENTENCE_TRANSFORMERS=true`, it attempts to use `sentence-transformers` with the `all-MiniLM-L6-v2` model. If loading fails, it falls back to hashing embeddings.

### 18.5 Duplicate Detection

Duplicate scoring combines:

- Embedding cosine similarity.
- AI/generated tag overlap.
- Topic match.
- Token overlap.

Questions with meaningful similarity are returned as candidates. A question is marked as a possible duplicate if the strongest candidate has similarity of at least `0.78`.

### 18.6 Personalized Feed Score

The recommendation service calculates a feed score using:

```text
feed_score =
  0.35 * interest_similarity
+ 0.20 * content_popularity
+ 0.15 * rating_score
+ 0.15 * recency_score
+ 0.10 * joined_sub_bonus
+ 0.05 * comment_activity_score
```

This makes the feed relevant while still considering popular and recent posts.

### 18.7 Comment Moderation

Comment moderation uses:

- Toxic word detection.
- Low-effort answer detection.
- URL spam signals.
- Repeated character patterns.
- Uppercase ratio.
- Relevance and answer quality scoring.

Status rules:

- Toxicity greater than or equal to `0.75`: hidden.
- Toxicity greater than or equal to `0.45`, quality at or below `35`, or low-effort answer: flagged.
- Otherwise: active.

## 19. User Interface Pages

| Route | Template | Purpose |
| --- | --- | --- |
| `/` | `home.html` | Home feed and landing experience |
| `/login` | `login.html` | User login |
| `/register` | `register.html` | User signup |
| `/questions/new` | `create_question.html` | Ask a question |
| `/questions/<question_id>` | `question_detail.html` | View question and discussion |
| `/subs/new` | `create_sub.html` | Create community |
| `/subs/<slug>` | `sub_detail.html` | View community and posts |
| `/search` | `search.html` | Search page |
| `/users/<user_id>` | `profile.html` | User profile |
| `/admin` | `admin.html` | Admin moderation dashboard |

## 20. API Reference

### 20.1 Authentication APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | No | Register a new user |
| POST | `/api/auth/login` | No | Log in and receive JWT tokens |
| POST | `/api/auth/refresh` | Refresh token | Generate a new access token |
| GET | `/api/auth/me` | Yes | Get current logged-in user |
| POST | `/api/auth/logout` | Yes | Revoke current access token |

### 20.2 User APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| GET | `/api/users/<user_id>` | No | Get public user profile |
| GET | `/api/users/<user_id>/activity` | Yes | Get user activity events |
| GET | `/api/users/<user_id>/interests` | Yes | Get user interest profile |
| PUT | `/api/users/profile` | Yes | Update current user's profile |

### 20.3 Sub APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| POST | `/api/subs` | Yes | Create a community |
| GET | `/api/subs` | No | List communities |
| GET | `/api/subs/recommended` | Yes | Get recommended communities |
| GET | `/api/subs/<slug>` | No | Get community details and posts |
| POST | `/api/subs/<sub_id>/join` | Yes | Join a community |
| POST | `/api/subs/<sub_id>/leave` | Yes | Leave a community |
| POST | `/api/subs/<sub_id>/rate` | Yes | Rate a community |

### 20.4 Question APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| POST | `/api/questions` | Yes | Create a question |
| GET | `/api/questions` | No | List questions |
| GET | `/api/questions/feed` | Yes | Get personalized feed |
| GET | `/api/questions/trending` | No | Get trending questions |
| GET | `/api/questions/<question_id>` | Optional | Get question detail |
| PUT | `/api/questions/<question_id>` | Yes | Update own question or moderator/admin edit |
| DELETE | `/api/questions/<question_id>` | Yes | Soft-delete own question or moderator/admin delete |
| POST | `/api/questions/<question_id>/vote` | Yes | Vote on a question |
| POST | `/api/questions/<question_id>/rate` | Yes | Rate a question |
| GET | `/api/questions/<question_id>/similar` | No | Get similar questions |

### 20.5 Comment APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| POST | `/api/questions/<question_id>/comments` | Yes | Add an answer/comment |
| GET | `/api/questions/<question_id>/comments` | No | Get comment tree |
| GET | `/api/questions/<question_id>/comments/summary` | No | Get discussion summary |
| PUT | `/api/comments/<comment_id>` | Yes | Edit own comment or moderator/admin edit |
| DELETE | `/api/comments/<comment_id>` | Yes | Soft-delete own comment or moderator/admin delete |
| POST | `/api/comments/<comment_id>/reply` | Yes | Reply to a comment |
| POST | `/api/comments/<comment_id>/vote` | Yes | Vote on a comment |
| POST | `/api/comments/<comment_id>/rate` | Yes | Rate a comment |
| POST | `/api/comments/<comment_id>/best-answer` | Yes | Mark best answer as question owner |

### 20.6 Search and AI APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| GET | `/api/search?q=<query>` | Optional | Search questions, subs, and users |
| GET | `/api/search/questions?q=<query>` | No | Search questions only |
| GET | `/api/search/subs?q=<query>` | No | Search subs only |
| GET | `/api/search/semantic?q=<query>` | Optional | Semantic-style question search |
| POST | `/api/ai/analyze-question` | No | Analyze question metadata |
| POST | `/api/ai/check-duplicate` | No | Check duplicate candidates |
| GET | `/api/ai/user-interest-profile` | Yes | Get current user's AI interest profile |
| GET | `/api/ai/trending-topics` | No | Get trending topic scores |

### 20.7 Admin APIs

| Method | Endpoint | Auth Required | Purpose |
| --- | --- | --- | --- |
| GET | `/api/admin/flagged` | Admin/Moderator | Get flagged or hidden content |
| POST | `/api/admin/content/<target_type>/<target_id>/hide` | Admin/Moderator | Hide question/comment |
| POST | `/api/admin/content/<target_type>/<target_id>/restore` | Admin/Moderator | Restore content |
| DELETE | `/api/admin/content/<target_type>/<target_id>` | Admin/Moderator | Soft-delete content |

## 21. Exemplar Inputs and Outputs

The following examples use placeholder IDs, tokens, and timestamps. Actual values will differ when the application runs.

### 21.1 Register User

Request:

```http
POST /api/auth/register
Content-Type: application/json
```

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "Test@123",
  "interests": ["Machine Learning", "Python"]
}
```

Expected response:

```json
{
  "ok": true,
  "message": "Registered successfully",
  "data": {
    "access_token": "<jwt-access-token>",
    "refresh_token": "<jwt-refresh-token>",
    "user": {
      "_id": "665f1a1a1111111111111111",
      "username": "alice",
      "email": "alice@example.com",
      "bio": "",
      "avatar_url": "",
      "role": "user",
      "joined_subs": [],
      "interests": ["Machine Learning", "Python"],
      "interest_vector": {
        "Machine Learning": 0.5,
        "Python": 0.5
      },
      "reputation_score": 0,
      "activity_stats": {
        "posts_count": 0,
        "comments_count": 0,
        "upvotes_given": 0,
        "downvotes_given": 0,
        "subs_joined": 0,
        "reports_made": 0
      }
    }
  }
}
```

### 21.2 Login User

Request:

```http
POST /api/auth/login
Content-Type: application/json
```

```json
{
  "login": "alice",
  "password": "Test@123"
}
```

Expected response:

```json
{
  "ok": true,
  "message": "Logged in successfully",
  "data": {
    "access_token": "<jwt-access-token>",
    "refresh_token": "<jwt-refresh-token>",
    "user": {
      "_id": "665f1a1a1111111111111111",
      "username": "alice",
      "email": "alice@example.com",
      "role": "user"
    }
  }
}
```

### 21.3 Create Community/Sub

Request:

```http
POST /api/subs
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "name": "Machine Learning",
  "description": "Discuss ML algorithms, model training, datasets, and AI projects.",
  "tags": ["Machine Learning", "AI", "Data Science"],
  "category": "Machine Learning"
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "_id": "665f1b2b2222222222222222",
    "name": "Machine Learning",
    "slug": "machine-learning",
    "description": "Discuss ML algorithms, model training, datasets, and AI projects.",
    "created_by": "665f1a1a1111111111111111",
    "members": ["665f1a1a1111111111111111"],
    "moderators": ["665f1a1a1111111111111111"],
    "tags": ["Machine Learning", "AI", "Data Science"],
    "category": "Machine Learning",
    "rating_score": 0.0,
    "total_ratings": 0,
    "ai_topic_label": "Machine Learning"
  }
}
```

### 21.4 Create Question With AI Enrichment

Request:

```http
POST /api/questions
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "sub_id": "665f1b2b2222222222222222",
  "title": "How can a recommendation system show posts based on user interests?",
  "body": "I am creating a Reddit-like platform and want to recommend posts based on user likes, comments, joined communities, and viewed questions. What ML approach should I use?",
  "tags": ["Recommendation System", "Machine Learning", "Personalization"]
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "_id": "665f2c3c3333333333333333",
    "title": "How can a recommendation system show posts based on user interests?",
    "body": "I am creating a Reddit-like platform and want to recommend posts based on user likes, comments, joined communities, and viewed questions. What ML approach should I use?",
    "posted_by": "665f1a1a1111111111111111",
    "sub_id": "665f1b2b2222222222222222",
    "tags": ["Recommendation System", "Machine Learning", "Personalization"],
    "ai_generated_tags": [
      "Recommendation System",
      "Machine Learning",
      "Personalization",
      "User Interest"
    ],
    "ai_topic": "Machine Learning",
    "ai_difficulty_level": "Advanced",
    "ai_summary": "I am creating a Reddit-like platform and want to recommend posts based on user likes, comments, joined communities, and viewed questions.",
    "embedding_vector": ["<128-dimensional float vector>"],
    "upvotes": 0,
    "downvotes": 0,
    "rating_score": 0.0,
    "total_ratings": 0,
    "views_count": 0,
    "comments_count": 0,
    "is_duplicate_possible": false,
    "duplicate_candidates": [],
    "status": "active",
    "author": {
      "username": "alice",
      "avatar_url": ""
    },
    "sub": {
      "name": "Machine Learning",
      "slug": "machine-learning"
    }
  }
}
```

### 21.5 Analyze Question Before Posting

Request:

```http
POST /api/ai/analyze-question
Content-Type: application/json
```

```json
{
  "title": "How do I secure JWT authentication in Flask?",
  "body": "I need backend security with access tokens, refresh tokens, and protected routes.",
  "tags": ["Flask", "JWT"]
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "ai_generated_tags": ["Flask", "JWT", "Authentication", "Backend", "Security"],
    "ai_topic": "Web Development",
    "ai_difficulty_level": "Intermediate",
    "ai_summary": "I need backend security with access tokens, refresh tokens, and protected routes.",
    "embedding_vector": ["<128-dimensional float vector>"],
    "duplicate_candidates": [
      {
        "question_id": "665f2c3c3333333333333333",
        "title": "How can I secure JWT authentication in a Flask application?",
        "similarity": 0.84
      }
    ]
  }
}
```

### 21.6 Add High-Quality Comment

Request:

```http
POST /api/questions/665f2c3c3333333333333333/comments
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "body": "Use embeddings and a user interest vector, then rank posts with recency, popularity, ratings, and joined-community signals."
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "_id": "665f3d4d4444444444444444",
    "question_id": "665f2c3c3333333333333333",
    "parent_comment_id": null,
    "body": "Use embeddings and a user interest vector, then rank posts with recency, popularity, ratings, and joined-community signals.",
    "posted_by": "665f1a1a1111111111111111",
    "ai_quality_score": 70,
    "ai_toxicity_score": 0.0,
    "ai_summary": "Use embeddings and a user interest vector, then rank posts with recency, popularity, ratings, and joined-community signals.",
    "upvotes": 0,
    "downvotes": 0,
    "rating_score": 0.0,
    "total_ratings": 0,
    "is_best_answer": false,
    "status": "active",
    "author": {
      "username": "alice",
      "avatar_url": ""
    },
    "replies": []
  }
}
```

### 21.7 Add Toxic or Low-Effort Comment

Request:

```http
POST /api/questions/665f2c3c3333333333333333/comments
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "body": "lol stupid question"
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "_id": "665f3d4d5555555555555555",
    "body": "lol stupid question",
    "ai_quality_score": 30,
    "ai_toxicity_score": 0.6,
    "status": "flagged",
    "is_best_answer": false,
    "replies": []
  }
}
```

### 21.8 Reply to a Comment

Request:

```http
POST /api/comments/665f3d4d4444444444444444/reply
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "body": "That ranking approach is suitable for a first production version."
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "_id": "665f3d4d6666666666666666",
    "question_id": "665f2c3c3333333333333333",
    "parent_comment_id": "665f3d4d4444444444444444",
    "body": "That ranking approach is suitable for a first production version.",
    "status": "active"
  }
}
```

### 21.9 Vote on a Question

Request:

```http
POST /api/questions/665f2c3c3333333333333333/vote
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "vote_type": "upvote"
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "target_type": "question",
    "target_id": "665f2c3c3333333333333333",
    "vote_type": "upvote",
    "upvotes": 1,
    "downvotes": 0
  }
}
```

### 21.10 Rate a Question

Request:

```http
POST /api/questions/665f2c3c3333333333333333/rate
Authorization: Bearer <jwt-access-token>
Content-Type: application/json
```

```json
{
  "rating_value": 5
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "target_type": "question",
    "target_id": "665f2c3c3333333333333333",
    "rating_score": 5.0,
    "total_ratings": 1,
    "rating_value": 5
  }
}
```

### 21.11 Get Personalized Feed

Request:

```http
GET /api/questions/feed
Authorization: Bearer <jwt-access-token>
```

Expected response:

```json
{
  "ok": true,
  "data": [
    {
      "_id": "665f2c3c3333333333333333",
      "title": "How can a recommendation system show posts based on user interests?",
      "ai_topic": "Machine Learning",
      "rating_score": 5.0,
      "upvotes": 1,
      "comments_count": 2,
      "feed_score": 0.69215,
      "author": {
        "username": "ml_student",
        "avatar_url": ""
      },
      "sub": {
        "name": "Machine Learning",
        "slug": "machine-learning"
      }
    }
  ]
}
```

### 21.12 Keyword Search

Request:

```http
GET /api/search?q=token login security
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "questions": [
      {
        "_id": "665f2c3c7777777777777777",
        "title": "How can I secure JWT authentication in a Flask application?",
        "ai_topic": "Web Development",
        "search_score": 5
      }
    ],
    "subs": [
      {
        "_id": "665f1b2b8888888888888888",
        "name": "Cybersecurity",
        "slug": "cybersecurity"
      }
    ],
    "users": []
  }
}
```

### 21.13 Semantic Search

Request:

```http
GET /api/search/semantic?q=capital market
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "questions": [
      {
        "_id": "665f2c3c9999999999999999",
        "title": "What is the difference between stock market and capital market?",
        "ai_topic": "Finance",
        "semantic_score": 0.72
      }
    ]
  }
}
```

### 21.14 Check Duplicate Question

Request:

```http
POST /api/ai/check-duplicate
Content-Type: application/json
```

```json
{
  "title": "How to implement secure JWT login in Flask?",
  "body": "I want to build login using JWT in Flask and protect APIs securely.",
  "tags": ["Flask", "JWT", "Authentication", "Security"]
}
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "is_duplicate_possible": true,
    "duplicate_candidates": [
      {
        "question_id": "665f2c3c7777777777777777",
        "title": "How can I secure JWT authentication in a Flask application?",
        "similarity": 0.84
      }
    ]
  }
}
```

### 21.15 Admin Flagged Content

Request:

```http
GET /api/admin/flagged
Authorization: Bearer <admin-jwt-access-token>
```

Expected response:

```json
{
  "ok": true,
  "data": {
    "questions": [],
    "comments": [
      {
        "_id": "665f3d4d5555555555555555",
        "body": "lol stupid question",
        "status": "flagged",
        "ai_toxicity_score": 0.6,
        "ai_quality_score": 30
      }
    ]
  }
}
```

### 21.16 Validation Error

Request:

```http
POST /api/auth/register
Content-Type: application/json
```

```json
{
  "username": "ab",
  "email": "bad@example.com",
  "password": "123"
}
```

Expected response:

```json
{
  "ok": false,
  "error": "Username must be at least 3 characters"
}
```

### 21.17 Unauthorized Error

Request:

```http
GET /api/auth/me
```

Expected response:

```json
{
  "msg": "Missing Authorization Header"
}
```

Note: Flask-JWT-Extended may return its own error shape for missing or invalid JWT values.

## 22. Test Plan

### 22.1 Testing Strategy

The project uses pytest and mongomock. Each test creates an isolated Flask app configured with a `mongomock://` MongoDB URI. Collections are dropped and indexes are recreated before each test context.

### 22.2 Automated Test Coverage

| Test File | Coverage |
| --- | --- |
| `tests/test_auth.py` | Registration, login, invalid password, protected route requirement |
| `tests/test_questions.py` | Create, read, update own question, prevent editing another user's question |
| `tests/test_comments.py` | Add comment, reply, rate comment, mark best answer |
| `tests/test_ratings_votes.py` | Update existing rating and changed vote behavior |
| `tests/test_recommendations.py` | Topic/tag/difficulty detection, duplicate detection, personalized feed, toxic comment flagging |
| `tests/test_search.py` | Keyword search and semantic search fallback |

### 22.3 Sample Test Cases

| Test Case | Input | Expected Output |
| --- | --- | --- |
| Register valid user | username, email, password, interests | HTTP 201, tokens returned, no password hash in response |
| Login valid user | login and password | HTTP 200, user email returned |
| Login invalid password | wrong password | HTTP 400 |
| Create question | valid JWT, sub ID, title, body, tags | HTTP 201, AI metadata generated |
| Edit other user's question | second user's JWT | HTTP 400 |
| Add good comment | meaningful answer body | HTTP 201, quality score greater than 35 |
| Add toxic comment | "lol stupid question" | status flagged or hidden |
| Repeat rating | rating 3 then rating 5 | one rating record, score updated to 5 |
| Change vote | upvote then downvote | upvotes 0, downvotes 1 |
| Keyword search | `token login security` | JWT/security question appears |
| Semantic search | `capital market` | finance question appears |

## 23. Setup and Execution Guide

### 23.1 Create Virtual Environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 23.2 Install Dependencies

```bash
pip install -r requirements.txt
```

### 23.3 Configure Environment

Create `.env` from `.env.example`:

```bash
cp .env.example .env
```

Recommended safe local values:

```text
FLASK_ENV=development
SECRET_KEY=<strong-random-secret>
JWT_SECRET_KEY=<strong-random-jwt-secret>
MONGO_URI=mongodb://localhost:27017/intelliforum
JWT_ACCESS_TOKEN_EXPIRES_MINUTES=60
JWT_REFRESH_TOKEN_EXPIRES_DAYS=7
APP_NAME=IntelliForum
ENABLE_SENTENCE_TRANSFORMERS=false
```

Important: production secrets and database credentials should not be committed to a repository.

### 23.4 Start MongoDB

Local MongoDB:

```bash
mongod
```

MongoDB Atlas can also be used by setting `MONGO_URI` to an Atlas connection string.

### 23.5 Create Indexes

```bash
python scripts/create_indexes.py
```

Expected console output:

```text
MongoDB indexes and validators are ready.
```

### 23.6 Seed Demo Data

```bash
python scripts/seed_demo_data.py
```

Expected console output:

```text
Seeded IntelliForum demo data.
Demo accounts:
- admin / Admin@123 (admin)
- ml_student / Test@123 (user)
- web_dev / Test@123 (user)
- cyber_learner / Test@123 (user)
- finance_beginner / Test@123 (user)
- random_user / Test@123 (user)
```

### 23.7 Run Application

```bash
python run.py
```

Open:

```text
http://127.0.0.1:5000
```

### 23.8 Run Tests

```bash
pytest
```

Expected result:

```text
All tests should pass when dependencies are installed correctly.
```

## 24. Demo Accounts

| Username | Email | Password | Role | Expected Demo Behavior |
| --- | --- | --- | --- | --- |
| `admin` | `admin@intelliforum.com` | `Admin@123` | admin | Can open `/admin` and moderate flagged content |
| `ml_student` | `ml@student.com` | `Test@123` | user | Sees ML/recommendation content first |
| `web_dev` | `web@developer.com` | `Test@123` | user | Sees Flask, JWT, MongoDB, backend content first |
| `cyber_learner` | `cyber@learner.com` | `Test@123` | user | Sees JWT/localStorage/security content first |
| `finance_beginner` | `finance@beginner.com` | `Test@123` | user | Sees finance/capital-market content first |
| `random_user` | `random@demo.com` | `Test@123` | user | Used for general and moderation demo data |

## 25. Demonstration Script

Use this sequence for a practical project presentation:

1. Start MongoDB.
2. Run `python scripts/create_indexes.py`.
3. Run `python scripts/seed_demo_data.py`.
4. Run `python run.py`.
5. Open `http://127.0.0.1:5000`.
6. Log in as `ml_student` with `Test@123`.
7. Show that ML/recommendation questions appear first in the feed.
8. Search for `token login security`.
9. Show JWT/security results.
10. Search semantic query `capital market`.
11. Show the finance question.
12. Create a new question and explain generated tags, topic, summary, difficulty, and duplicate candidates.
13. Add a high-quality answer and show its quality score.
14. Add a low-effort/toxic comment in a demo environment and show it being flagged.
15. Log in as `admin` with `Admin@123`.
16. Open `/admin` and review flagged content.

## 26. Deployment Plan

### 26.1 Gunicorn

Production-style start command:

```bash
gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 2
```

### 26.2 Docker

Build:

```bash
docker build -t intelliforum .
```

Run:

```bash
docker run --env-file .env -p 5000:5000 intelliforum
```

### 26.3 Hosting Platforms

For platforms such as Render or Railway:

```text
Build command: pip install -r requirements.txt
Start command: gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 2
```

Required environment variables:

- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `MONGO_URI`
- `APP_NAME`
- `CORS_ORIGINS`
- `RATELIMIT_STORAGE_URI`
- `ENABLE_SENTENCE_TRANSFORMERS`

## 27. Security Considerations

Implemented:

- Password hashing with bcrypt.
- JWT-based protected routes.
- Refresh token support.
- Role-based admin/moderator authorization.
- Rate limits on registration and login routes.
- Password hash removed from public user responses.
- Soft deletion for recoverable moderation workflows.

Recommended for production:

- Use strong random values for secrets.
- Store JWTs in HTTP-only secure cookies for browser clients.
- Serve only over HTTPS.
- Restrict `CORS_ORIGINS` instead of using `*`.
- Use a persistent rate-limit backend such as Redis.
- Do not store database credentials in committed files.
- Replace in-memory JWT blocklist with persistent revocation storage.
- Add CSRF protection if cookie-based authentication is adopted.
- Add structured audit logs for admin moderation actions.

## 28. Limitations

- AI logic is lightweight and local; it is suitable for demonstration but not equivalent to a full production ML pipeline.
- Hashing embeddings are fast but less semantically rich than transformer embeddings.
- JWT logout uses an in-memory blocklist, so revoked tokens may become valid again after server restart.
- The frontend is template-based rather than a modern single-page application.
- Real-time notifications and websockets are not implemented.
- Collaborative filtering is not fully implemented.
- Admin reports and notifications have indexes but limited visible workflow implementation.
- Production secret management must be improved before public deployment.

## 29. Future Enhancements

- Add full report/flag submission by users.
- Add notification delivery for answers, replies, votes, and moderation decisions.
- Add saved posts UI and API workflow.
- Add collaborative filtering and similar-user recommendations.
- Add richer transformer-based semantic search by default.
- Add Redis for rate limiting, caching, and JWT blocklist persistence.
- Add pagination metadata to list responses.
- Add OpenAPI/Swagger documentation.
- Add more granular moderation states and audit trails.
- Add email verification and password reset.
- Add admin analytics for user growth, trending topics, and moderation workload.
- Add frontend enhancements such as richer editor controls and profile customization.

## 30. Conclusion

IntelliForum demonstrates a practical AI-assisted community Q&A platform. It combines core forum functionality with personalization, search, AI metadata generation, duplicate detection, content quality scoring, and moderation support. The project is modular, testable, and ready for academic demonstration or further development into a larger production application.

The main strength of the system is that AI is integrated directly into user workflows. Questions become easier to organize, comments become easier to moderate, and feeds become more relevant to each user over time.

## 31. Appendix A: Important Commands

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/create_indexes.py
python scripts/seed_demo_data.py
python run.py
pytest
```

## 32. Appendix B: Useful Demo Queries

```text
token login security
capital market
recommend posts based on interest
secure JWT Flask
MongoDB or SQL database
```

## 33. Appendix C: Common Response Format

Successful API response:

```json
{
  "ok": true,
  "message": "Optional success message",
  "data": {}
}
```

Application error response:

```json
{
  "ok": false,
  "error": "Readable error message"
}
```

JWT extension errors may use the Flask-JWT-Extended default shape:

```json
{
  "msg": "Missing Authorization Header"
}
```

## 34. Appendix D: Glossary

| Term | Meaning |
| --- | --- |
| Sub | A topic-based community inside IntelliForum |
| JWT | JSON Web Token used for API authentication |
| Access Token | Short-lived token used to access protected APIs |
| Refresh Token | Longer-lived token used to obtain a new access token |
| AI Topic | Topic label generated from question/sub text |
| AI Tags | Automatically generated tags based on keywords and content |
| Embedding | Numeric vector representation of text |
| Semantic Search | Search based on vector similarity rather than only exact keyword matches |
| Interest Vector | Weighted user profile based on interests and behavior |
| Feed Score | Recommendation score used to rank personalized questions |
| Toxicity Score | Numeric estimate of harmful or low-quality comment content |
| Best Answer | Answer selected by the question owner as most useful |
