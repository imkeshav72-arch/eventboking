# 🎫 EventSphere — Event Booking & Management Platform

Full-stack event booking platform with Python Flask backend and HTML/CSS/JS frontend.

## Features
- 🎭 Browse events by category
- 🔍 Search by name or city
- 💺 Real-time seat availability
- 📧 Booking confirmation with ID
- 📱 Fully responsive

## Structure
```
event-booking/
├── backend/   app.py, requirements.txt
├── frontend/  index.html
└── README.md
```

## Quick Start
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python app.py   # http://localhost:5000

cd frontend
python -m http.server 8080   # http://localhost:8080
```

## API Endpoints
| Method | Route | Description |
|--------|-------|-------------|
| GET | /api/events | List all events |
| GET | /api/events/:id | Get event details |
| POST | /api/bookings | Book tickets |
| GET | /api/categories | Get categories |

## Tech Stack
Python 3.9+, Flask, SQLite, HTML5, CSS3, Vanilla JS
