# AI Resume Analyzer

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![React](https://img.shields.io/badge/react-18-61dafb.svg)
![Flask](https://img.shields.io/badge/flask-3-black.svg)
![MongoDB](https://img.shields.io/badge/mongodb-atlas-47A248.svg)
![Gemini](https://img.shields.io/badge/AI-Gemini-4285F4.svg)

Production-ready AI Resume Analyzer built with React Create React App, Tailwind CSS, Flask, MongoDB Atlas, JWT authentication, Gemini API, and PyMuPDF.

## Features

- JWT register, login, logout, refresh token flow
- Profile APIs and dashboard statistics
- PDF resume upload with PyMuPDF text extraction
- ATS score, job match score, missing keywords, section analysis, and improvement recommendations
- Gemini-powered resume improvements, missing skills, project suggestions, interview prep, and career advice
- Analysis history stored in MongoDB
- Responsive Tailwind UI with dark mode, cards, charts, sidebar, loading states, and errors

## Folder Structure

```text
AI-Resume-analyser-production-setup/
├── backend/
│   ├── app/
│   │   ├── controllers/
│   │   ├── database/
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── __init__.py
│   │   └── config.py
│   ├── uploads/
│   ├── requirements.txt
│   ├── run.py
│   └── wsgi.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── styles/
│   │   └── utils/
│   └── package.json
├── .env.example
├── CONTRIBUTING.md
├── DEPLOYMENT.md
├── LICENSE
└── README.md
```

## Environment Variables

Copy `.env.example` to `backend/.env` and set real values.

```env
FLASK_ENV=production
FLASK_DEBUG=False
FLASK_SECRET_KEY=change-this-secret
MONGODB_URI=mongodb+srv://user:password@cluster.mongodb.net/ai_resume_analyzer
MONGODB_DB=ai_resume_analyzer
JWT_SECRET_KEY=change-this-jwt-secret
JWT_ACCESS_MINUTES=1440
JWT_REFRESH_DAYS=7
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-1.5-flash
CORS_ORIGINS=http://localhost:3000
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
UPLOAD_FOLDER=uploads
MAX_FILE_SIZE_MB=10
```

Create `frontend/.env`:

```env
REACT_APP_API_BASE_URL=http://localhost:5000/api
REACT_APP_API_TIMEOUT=30000
```

## Installation

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Backend runs at `http://localhost:5000`.

### Frontend

```bash
cd frontend
npm install
npm start
```

Frontend runs at `http://localhost:3000`.

## API Documentation

All protected routes require:

```http
Authorization: Bearer <access_token>
```

### Auth

```http
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh-token
POST /api/auth/logout
```

Register/login body:

```json
{
  "fullName": "Jane Doe",
  "email": "jane@example.com",
  "password": "password123"
}
```

### User

```http
GET /api/user/profile
PUT /api/user/profile
POST /api/user/change-password
GET /api/user/stats
DELETE /api/user/account
```

### Resume

```http
POST /api/resume/upload
GET /api/resume
GET /api/resume/history
GET /api/resume/:id
GET /api/resume/:id/download
POST /api/resume/:id/analyze
DELETE /api/resume/:id
```

Upload uses `multipart/form-data`:

- `file`: PDF resume
- `jobDescription`: optional target job description

### Analysis

```http
GET /api/analysis
GET /api/analysis/:id
GET /api/analysis/:id/report
GET /api/analysis/ats-score/:resumeId
GET /api/analysis/keywords/:resumeId
GET /api/analysis/suggestions/:resumeId
POST /api/analysis/analyze
POST /api/analysis/recommendations
```

## Deployment

Backend:

```bash
cd backend
gunicorn wsgi:app
```

Set production environment variables on your host, allow your frontend URL in `CORS_ORIGINS`, and use MongoDB Atlas for persistence.

Frontend:

```bash
cd frontend
npm run build
```

Deploy the `frontend/build` directory to Vercel, Netlify, or any static host. Set `REACT_APP_API_BASE_URL` to your deployed Flask API URL.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Keep frontend changes in CRA JavaScript, not Vite or TypeScript.
4. Keep backend changes inside the Flask MVC structure.
5. Open a pull request with a clear summary and verification notes.

## License

MIT. See [LICENSE](LICENSE).
