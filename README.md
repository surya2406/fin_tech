# Finance Dashboard Backend

Async FastAPI backend with SQLite for role-based financial dashboard APIs.

## Features

- User and role management (`viewer`, `analyst`, `admin`)
- Financial records CRUD with filters
- Dashboard summary analytics
- Role-based access control in API dependencies
- Input validation and consistent HTTP errors

## Project Structure

- `app/api`: Thin route handlers (calls service functions only)
- `app/services`: Core business logic
- `app/db`: SQLite table setup and async DB helpers
- `app/models`: Pydantic request/response models
- `app/core`: Config and permission rules

## Run

1. Install dependencies:
   - `pip install -r requirements.txt`
2. Start server:
   - `uvicorn app.main:app --reload`

## Authentication Approach

This sample uses a simple header-based identity for demo purposes.

- Pass `X-User-Id` in request headers.
- On startup, default admin user is seeded as:
  - `username`: `admin`
  - `id`: usually `1`

## Permissions

- `viewer`: read records and dashboard summary
- `analyst`: read records and dashboard summary
- `admin`: full records + user management

## Example APIs

- `GET /health`
- `POST /users` (admin)
- `GET /users` (admin)
- `PATCH /users/{user_id}` (admin)
- `POST /records` (admin)
- `GET /records` (viewer/analyst/admin)
- `PUT /records/{record_id}` (admin)
- `DELETE /records/{record_id}` (admin)
- `GET /dashboard/summary` (viewer/analyst/admin)

## Filtering and Pagination

`GET /records` query params:

- `type`: `income` or `expense`
- `category`: string
- `start_date`: `YYYY-MM-DD`
- `end_date`: `YYYY-MM-DD`
- `limit`: default `50`
- `offset`: default `0`
