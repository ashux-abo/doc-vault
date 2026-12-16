# Doc Vault

A backend API for storing documents securely, where each user can only see their own files. Uploads go straight to S3 through presigned URLs, and an AWS Lambda function will process each upload automatically.

I'm building this with Python, FastAPI and SQL to learn authentication, database design, and core AWS services (S3, Lambda, IAM) by using them. I develop it locally against Floci, a free open-source AWS emulator, so it costs nothing to build and test.

> **Status: work in progress.** Authentication and presigned uploads to S3 are working and tested locally. Download, list and delete endpoints, the Lambda, and IAM policies are next. See [Project status](#project-status).

## The problem

Apps that let users upload files tend to run into the same issues:

- **Access control:** users must never see or delete each other's files.
- **Server load:** routing every file through your own API server wastes bandwidth and memory.
- **Processing:** something needs to react when a file arrives (record metadata, generate thumbnails) without the API doing it all synchronously.
- **Permissions:** the API and background workers should have only the access they need, not full admin rights.

Doc Vault addresses these with:

1. JWT authentication and per-user ownership checks on every file operation.
2. Direct-to-S3 uploads and downloads via short-lived presigned URLs, so file bytes never pass through the API.
3. An event-driven Lambda triggered by S3 uploads, which updates the file's record in the database. _(planned)_
4. Separate least-privilege IAM roles for the API and for the Lambda, with a private bucket. _(planned)_

## Architecture

**Working today:**

```
Client
  |  1. register / login (JWT)
  |  2. POST /files/upload-url (JWT + filename, content type, size)
  v
FastAPI  <------------------------>  SQL database (users, files)
  |  - verifies the JWT
  |  - builds the S3 key on the server: {user_id}/{uuid}
  |  - signs a presigned PUT URL (local calculation, no call to S3)
  |  - saves a "pending" row, then returns the URL
  v
Client --3. PUT file directly--> S3 bucket (private)
```

**Planned next:**

```
S3 bucket --4. ObjectCreated event--> Lambda --5. update file row "pending" -> "completed"
```

## Tech stack

|Area|Choice|
|---|---|
|Language / framework|Python, FastAPI|
|Database|SQLite for local development, hosted Postgres planned before the Lambda step if the Lambda needs to reach the DB directly|
|ORM|SQLAlchemy 2.0|
|Auth|JWT (PyJWT, HS256), bcrypt password hashing|
|AWS client|boto3|
|Cloud (local)|Floci emulator in Docker: S3, Lambda, IAM|
|Cloud (target)|AWS: S3, Lambda, IAM|
|Testing|pytest, httpx (planned)|

## Project status

**Done**

- [x] Project setup: virtual environment, dependencies, `.gitignore`, secrets in `.env`
- [x] Database connection and `users` table
- [x] `POST /auth/register` with email validation, password length rules and duplicate-email check (409)
- [x] `POST /auth/login` returning a JWT access token
- [x] `GET /auth/me`, a protected route using a reusable `get_current_user` dependency
- [x] Floci running locally in Docker (S3, IAM and Lambda explored through its web console)
- [x] `files` table (owner, S3 key, filename, size, content type, status, created_at) with a `FileStatus` enum
- [x] AWS settings in configuration (endpoint, region, credentials, bucket, URL expiry)
- [x] `POST /files/upload-url`: authenticated, validated, returns a presigned S3 upload URL and saves a `pending` row
- [x] Verified end to end: uploaded a file to the Floci bucket with `curl` using the presigned URL

**Next**

- [ ] `GET /files/{id}/download-url` with an ownership check (404 when a file belongs to someone else)
- [ ] `GET /files` (list the current user's files) and `DELETE /files/{id}`
- [ ] Lambda triggered by S3 `ObjectCreated` that updates the file row to "completed"
- [ ] IAM: least-privilege policies for the API and the Lambda, stored as JSON files in the repo
- [ ] Tests for auth and file endpoints
- [ ] Dockerfile and a deployment attempt on real AWS (if account eligibility allows)

## API endpoints

|Method|Path|Auth|Description|Status|
|---|---|---|---|---|
|GET|`/health`|no|Health check|done|
|POST|`/auth/register`|no|Create an account|done|
|POST|`/auth/login`|no|Log in, receive a JWT (form fields: `username` = email, `password`)|done|
|GET|`/auth/me`|yes|Current user|done|
|POST|`/files/upload-url`|yes|Get a presigned S3 upload URL (body: `filename`, `content_type`, `size`)|done|
|GET|`/files/{id}/download-url`|yes|Get a presigned download URL|planned|
|GET|`/files`|yes|List the current user's files|planned|
|DELETE|`/files/{id}`|yes|Delete a file|planned|

Interactive docs are available at `http://127.0.0.1:8000/docs` while the server runs.

## Project structure

```
doc-vault/
├── .env              # secrets and settings (not committed)
├── .gitignore
├── compose.yaml      # Floci (local AWS emulator)
├── config.py         # settings loaded from environment / .env
├── database.py       # engine, session, Base, get_db dependency
├── enums.py          # FileStatus (pending, processing, completed, failed)
├── models.py         # SQLAlchemy tables (User, File)
├── schemas.py        # Pydantic request/response shapes
├── security.py       # password hashing, JWT creation
├── deps.py           # get_current_user dependency
├── s3.py             # boto3 client and presigned URL helper
├── auth.py           # /auth routes
├── files.py          # /files routes
├── main.py           # app creation and router wiring
└── requirements.txt
```

## Getting started

**Requirements:** Python 3.11+, Git, Docker Desktop (for the local AWS emulator).

bash

```bash
git clone <your-repo-url>
cd doc-vault
python -m venv .venv
source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

Create a `.env` file:

```
SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">

# Local emulator values. These are dummy credentials, not real secrets.
AWS_ENDPOINT_URL=http://localhost:4566
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
S3_BUCKET_NAME=doc-vault-dev
```

For real AWS, leave `AWS_ENDPOINT_URL` out and use real credentials that are never committed.

### Local AWS with Floci

`compose.yaml`:

yaml

```yaml
services:
  floci:
    image: floci/floci:latest
    ports:
      - "4566:4566"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./data:/app/data
    environment:
      FLOCI_STORAGE_MODE: hybrid
```

bash

```bash
docker compose up -d      # start the emulator in the background
docker compose ps         # check it is running
docker compose down       # stop it (data is kept in ./data)
```

Floci has a web console for browsing buckets and other resources. It has no login and can change every emulated resource, so keep it on localhost.

Create the bucket once (it is private by default):

bash

```bash
python -c "from s3 import s3_client; from config import settings; s3_client.create_bucket(Bucket=settings.s3_bucket_name)"
```

### Run the API

bash

```bash
python -m uvicorn main:app --reload
```

Leave that terminal open while you work. Then open `http://127.0.0.1:8000/docs`.

### Try the upload flow

1. In `/docs`, call `POST /auth/register`.
2. Click **Authorize**, enter your email as `username` and your password. (Calling `/auth/login` by itself does not attach the token to later requests.)
3. Call `POST /files/upload-url` with a body like:
    
    json
    
    ```json
    {"filename": "hello.txt", "content_type": "text/plain", "size": 12}
    ```
    
4. Copy the `upload_url` from the response and upload within 5 minutes. Keep the quotes around the URL, and send the same `Content-Type` that you requested:
    
    bash
    
    ```bash
    echo "hello vault" > hello.txt
    curl -i -X PUT -H "Content-Type: text/plain" --data-binary @hello.txt "<upload_url>"
    ```
    
5. Check the Floci console. The object appears in the bucket under `<your user id>/<uuid>`.

The API log will not show the upload, because the file went straight to S3. The database row stays `pending` until the Lambda is built.

Security notes
Never commit .env, AWS keys, or the local database file.
The bucket stays private. All access goes through presigned URLs.
Presigned URLs behave like temporary passwords. Never share real AWS ones publicly.
JWTs are signed with HS256 and expire after 60 minutes by default.
A 401 means "I don't know who you are" and a 403 means "I know you, but you're not allowed." Files that belong to someone else will return 404, so the API does not confirm which file ids exist.
