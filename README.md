# FastAPI OAuth Google Application

A containerized FastAPI application with Google OAuth authentication, PostgreSQL database, and SQLModel ORM.

## Features

- 🔐 Google OAuth 2.0 authentication
- 🗄️ PostgreSQL database with SQLModel ORM
- 🐳 Fully containerized with Docker
- 🔑 JWT-based session management
- 📝 Pydantic models for data validation
- 🎯 RESTful API design
- 📊 Adminer for database management

## Project Structure

```
.
├── main.py              # FastAPI application entry point
├── models.py            # SQLModel database models
├── database.py          # Database configuration
├── auth.py              # Authentication logic
├── requirements.txt     # Python dependencies
├── Dockerfile           # FastAPI container configuration
├── docker-compose.yml   # Multi-container orchestration
├── .env.example         # Environment variables template
└── README.md           # This file
```

## Prerequisites

- Docker and Docker Compose installed
- Google Cloud Console account for OAuth credentials

## Setup Instructions

### 1. Get Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google+ API
4. Go to "Credentials" → "Create Credentials" → "OAuth client ID"
5. Choose "Web application"
6. Add authorized redirect URIs:
   - `http://localhost:8000/auth/callback`
   - Add production URL when deploying
7. Copy your Client ID and Client Secret

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Google OAuth credentials
nano .env
```

Update the following values in `.env`:

- `GOOGLE_CLIENT_ID`: Your Google OAuth Client ID
- `GOOGLE_CLIENT_SECRET`: Your Google OAuth Client Secret
- `SECRET_KEY`: Generate using `openssl rand -hex 32`

### 3. Build and Run with Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d
```

This will start:

- **FastAPI app** on `http://localhost:8000`
- **PostgreSQL database** on `localhost:5432`
- **Adminer** (database UI) on `http://localhost:8080`

### 4. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Database UI**: http://localhost:8080 (Server: db, User: postgres, Password: postgres)

## API Endpoints

### Public Endpoints

- `GET /` - Root endpoint with API information
- `GET /auth/login` - Initiate Google OAuth login
- `GET /auth/callback` - OAuth callback handler

### Protected Endpoints (Requires Authentication)

- `GET /users/me` - Get current user profile
- `GET /users` - List all users
- `GET /users/{user_id}` - Get specific user
- `DELETE /users/{user_id}` - Delete user account

## Authentication Flow

1. User clicks "Login with Google"
2. User is redirected to Google OAuth consent screen
3. After approval, Google redirects to `/auth/callback` with authorization code
4. Backend exchanges code for access token
5. Backend fetches user info from Google
6. User is created/updated in database
7. JWT token is generated and returned
8. Frontend uses JWT token for subsequent requests

## Making Authenticated Requests

Include the JWT token in the Authorization header:

```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" http://localhost:8000/users/me
```

## Database Schema

### User Table

| Column     | Type     | Description                |
| ---------- | -------- | -------------------------- |
| id         | Integer  | Primary key                |
| email      | String   | User email (unique)        |
| google_id  | String   | Google user ID (unique)    |
| name       | String   | User display name          |
| picture    | String   | Profile picture URL        |
| created_at | DateTime | Account creation timestamp |
| updated_at | DateTime | Last update timestamp      |

## Development

### Running Locally Without Docker

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up PostgreSQL database locally
# Update DATABASE_URL in .env

# Run the application
uvicorn main:app --reload
```

### Database Migrations

The application automatically creates tables on startup. For production, consider using Alembic for migrations:

```bash
pip install alembic
alembic init alembic
# Configure and create migrations
```

## Docker Commands

```bash
# View logs
docker-compose logs -f web

# Stop services
docker-compose down

# Stop and remove volumes (deletes database data)
docker-compose down -v

# Rebuild containers
docker-compose up --build

# Execute commands in container
docker-compose exec web bash
docker-compose exec db psql -U postgres -d fastapi_oauth
```

## Production Deployment

For production deployment:

1. Generate a secure `SECRET_KEY`: `openssl rand -hex 32`
2. Use a managed PostgreSQL service (AWS RDS, Google Cloud SQL, etc.)
3. Update `GOOGLE_REDIRECT_URI` to your production domain
4. Remove the `--reload` flag from the uvicorn command
5. Use a production WSGI server (already using uvicorn)
6. Set up HTTPS/SSL certificates
7. Configure CORS if using a separate frontend
8. Set up environment-specific configurations
9. Use Docker secrets for sensitive data
10. Implement rate limiting and security headers

## Security Considerations

- Never commit `.env` file to version control
- Use strong, unique `SECRET_KEY` in production
- Keep Google OAuth credentials secure
- Implement rate limiting for API endpoints
- Add CORS configuration for production
- Use HTTPS in production
- Regularly update dependencies
- Implement proper error handling
- Add request validation and sanitization

## Troubleshooting

### Database Connection Issues

```bash
# Check if database is running
docker-compose ps

# View database logs
docker-compose logs db

# Restart database
docker-compose restart db
```

### OAuth Issues

- Verify redirect URI matches exactly in Google Console
- Check that credentials are correctly set in `.env`
- Ensure FRONTEND_URL is accessible

### Container Issues

```bash
# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
