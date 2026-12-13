# LabHub · UFPA Tucuruí

Web system for booking laboratories and renting hardware equipment, with institutional login via Google
(professors @ufpa.br, students @tucurui.ufpa.br) and administrator access by e-mail and password.

> 🇧🇷 Leia em português: [LEIA-ME.md](LEIA-ME.md)

![React](https://img.shields.io/badge/React-20232A?style=flat&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat&logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat&logo=mongodb&logoColor=white)

<!-- Add screenshots here, for example:
<p align="center">
  <img src="docs/screenshots/dashboard.png" alt="Dashboard" width="45%">
  <img src="docs/screenshots/lab-schedule.png" alt="Lab weekly schedule" width="45%">
</p>
-->

## Why LabHub

At UFPA Tucuruí, booking a computer lab depended on a shared calendar, and borrowing hardware depended on a paper loan book and contacting the professor in charge. LabHub, developed as my undergraduate thesis (TCC) in Computer Engineering, brings both into a single web system with institutional login.

## Features

- **Institutional Google login**: professors (`@ufpa.br`) and students (`@tucurui.ufpa.br`), with the profile set by the e-mail domain
- **Lab booking** on a weekly schedule (Mon–Sun, 7am–10pm), with automatic blocking of overlapping reservations
- **Equipment rental** with availability calculated from the peak of simultaneous loans in the requested period
- **Admin panel** to manage labs, equipment and reservations; cancelling someone else's booking requires a reason
- **In-app notifications** when a reservation is cancelled
- Session stored as a JWT in an httpOnly cookie

## Architecture

```
frontend/   React + TypeScript + Vite + Tailwind (shadcn/ui), TanStack Query
backend/    FastAPI REST API (routers, models, lib), MongoDB
docs/       SPEC.md: business rules, data model and API reference
```

The full specification is in [docs/SPEC.md](docs/SPEC.md).

---

# Running locally

## Prerequisites

- Python 3.11+
- Node.js 20+ and Yarn (`npm install -g yarn`)
- MongoDB 6+ running at `mongodb://localhost:27017` (or another address set in `MONGO_URL`)
- A **Google Client ID** (see "Setting up Google login")

## Setting up Google login

1. Go to the [Google Cloud Console](https://console.cloud.google.com/) and create (or choose) a project.
2. Go to **APIs & Services → OAuth consent screen** and configure the app.
3. Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**, type **Web application**.
4. Under **Authorized JavaScript origins**, add `http://localhost:3000` (and your real domain in production).
5. Copy the generated Client ID. It is used by both the backend and the frontend.

## 1. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\activate
# Windows (Git Bash):   source .venv/Scripts/activate
# Linux/macOS:          source .venv/bin/activate
pip install -r requirements-local.txt
cp .env.example .env
```

Edit `backend/.env`:

```
MONGO_URL="mongodb://localhost:27017"
DB_NAME="labhub"
CORS_ORIGINS="http://localhost:3000"
JWT_SECRET="<generate a random value, see below>"
APP_TZ=America/Belem
PROFESSOR_DOMAIN=ufpa.br
STUDENT_DOMAIN=tucurui.ufpa.br
GOOGLE_CLIENT_ID=<your-client-id>.apps.googleusercontent.com
ADMIN_NAME="Administrador (Admin)"
ADMIN_EMAIL=<administrator e-mail>
ADMIN_PASSWORD=<strong password>
```

To generate the `JWT_SECRET` and a strong password:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Then create the initial data and start the API:

```bash
python seed.py                # creates the administrator, the labs and the equipment
uvicorn server:app --host 127.0.0.1 --port 8001 --reload
```

> `requirements-local.txt` contains only what is needed to run locally. `requirements.txt` is the full
> environment, with many packages the system does not use.

## 2. Frontend (React + Vite)

```bash
cd frontend
yarn install
```

Create the file `frontend/.env` with the **same** Client ID used in the backend:

```
VITE_GOOGLE_CLIENT_ID=<your-client-id>.apps.googleusercontent.com
```

Start the development server:

```bash
yarn dev                      # http://localhost:3000 (/api calls are proxied to port 8001)
```

> Vite only reads `.env` at startup. If you change the file, stop `yarn dev` (Ctrl+C) and run it again.

## 3. Access

- **Administrator:** at `/login`, open "Administrator access" and sign in with the `ADMIN_EMAIL` and
  `ADMIN_PASSWORD` defined in `backend/.env`. To change the password, edit the `.env` and run `python seed.py`
  again.
- **Professors and students:** at `/login` or `/primeiro-acesso`, click **Sign in with Google** and choose your
  institutional account. The backend validates the Google token and only accepts e-mails from the
  `PROFESSOR_DOMAIN` and `STUDENT_DOMAIN` domains. The profile (Professor or Student) is set by the domain on
  first access.
- **Test session (without Google):** to test without going through Google login, generate a token and store it
  as the `session` cookie in the browser (DevTools → Application → Cookies → `http://localhost:3000`):

  ```bash
  cd backend
  python make_test_session.py prof.teste@ufpa.br "Prof Teste"
  ```

## Troubleshooting

- **Google button does not appear:** check `VITE_GOOGLE_CLIENT_ID` in `frontend/.env` and restart `yarn dev`.
- **Google "origin_mismatch" error:** the origin `http://localhost:3000` must be listed under "Authorized
  JavaScript origins" in the Google Cloud Console.
- **500 error when signing in with Google:** `GOOGLE_CLIENT_ID` is missing from `backend/.env`.
- **`seed.py` asks for ADMIN_EMAIL and ADMIN_PASSWORD:** set both variables in `backend/.env`.
- **MongoDB connection refused:** make sure MongoDB is running and that `MONGO_URL` is correct.

## Before deploying

- Set `CORS_ORIGINS` to the real origins, without using `*`.
- Use strong, unique values for `JWT_SECRET` and `ADMIN_PASSWORD`.
- Enable the secure cookie and serve everything over HTTPS.
- Register the production domain under "Authorized JavaScript origins" in the Google Cloud Console.
- Never commit the `.env` files.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).
