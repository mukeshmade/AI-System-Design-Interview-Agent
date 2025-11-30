# AI System Design Interview Agent

## Project Structure

```
.
├── backend
│   ├── main.py
│   ├── models
│   │   └── __init__.py
│   ├── routers
│   │   ├── __init__.py
│   │   ├── design.py
│   │   ├── critique.py
│   │   ├── diagram.py
│   │   ├── compare.py
│   │   ├── followup.py
│   │   ├── save.py
│   │   └── list.py
│   └── storage
│       └── __init__.py
├── frontend
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── assets/
└── task_progress.md
```

## How to Run

### 1. Backend

```sh
cd backend
python -m pip install fastapi uvicorn
python -m pip install fpdf
uvicorn main:app --reload
```
- For PDF export support, you must have `fpdf` installed. Install with: `python -m pip install fpdf`

### 2. Frontend

Simply open `frontend/index.html` in your browser (no build step needed).

### 3. Environment Variables

Copy `.env.example` to `.env` in `backend/` and edit as needed.

### 4. Folder Usage

- All backend code is in backend/.
- All frontend files are in frontend/.
- Assets for diagrams or downloads go in frontend/assets/.

---

## Features
- System Design Generator (Agent A): `/design`
- Architecture Critique (Agent B): `/critique`
- Diagram Generator (Agent C): `/diagram`
- Compare Two Designs: `/compare`
- Follow-Up Q&A: `/followup`
- Save & List Designs: `/save`, `/list`
- Scoring System: `/scoring`
- Interview Mode: `/interview`
- PDF Export: `/export_pdf`
- Low-Level Design (LLD): `/lld`
- Resume Bullet Generator: `/resume`

---

## .env.example

```
OPENAI_API_KEY=your_openai_key_here
