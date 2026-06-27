# Deployment Guide

## Backend

The backend is a Flask application served from `backend/wsgi.py`.

### Required Environment Variables

- `FLASK_SECRET_KEY`
- `MONGODB_URI`
- `MONGODB_DB`
- `JWT_SECRET_KEY`
- `GEMINI_API_KEY`
- `CORS_ORIGINS`
- `SERVER_PORT`
- `UPLOAD_FOLDER`

### Production Command

```bash
cd backend
pip install -r requirements.txt
gunicorn wsgi:app
```

On Windows development machines, use:

```bash
python run.py
```

## Frontend

The frontend is Create React App.

```bash
cd frontend
npm install
npm run build
```

Deploy `frontend/build` to a static hosting provider. Set:

```env
REACT_APP_API_BASE_URL=https://your-api-domain.com/api
REACT_APP_API_TIMEOUT=30000
```

## MongoDB Atlas

1. Create a MongoDB Atlas cluster.
2. Add your application server IP to Network Access.
3. Create a database user.
4. Put the connection string in `MONGODB_URI`.

## Gemini

Create a Gemini API key from Google AI Studio and set it as `GEMINI_API_KEY`.

## Security Checklist

- Use strong unique `FLASK_SECRET_KEY` and `JWT_SECRET_KEY`.
- Keep `GEMINI_API_KEY` server-side only.
- Set `CORS_ORIGINS` to your real frontend domains.
- Use HTTPS in production.
- Store uploaded files in durable private storage for multi-instance deployments.
