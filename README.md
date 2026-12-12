# Forno-Restaurant-Reservation
Full-stack restaurant reservation platform built with Flask and MongoDB Atlas.
# Forno — Full-Stack Restaurant Site (Python/Flask + MongoDB backend)

This project has two parts:
- `frontend/index.html` — the restaurant website (floor plan + reservation form)
- `backend/` — a Python (Flask) API that saves reservations into MongoDB

The form on the site sends data to your own backend, and every reservation is stored as a real database record you can view, confirm, or cancel from an admin page.

---

## Part 1 — Your MongoDB Atlas database

You've already done this part if you have a working connection string from Atlas. It should look like:
```
mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/forno?appName=Cluster0
```
Make sure:
- `<username>` and `<password>` are your real database user credentials
- Any special characters in the password are URL-encoded (e.g. `@` → `%40`)
- `forno` appears as the database name right after `.net/`

If you don't have this yet: create a free account at https://www.mongodb.com/cloud/atlas/register, create a free M0 cluster, a database user, and allow network access from anywhere.

---

## Part 2 — Run the Python backend

**Requirements:** [Python 3.9+](https://www.python.org/downloads/) installed. Check with:
```bash
python --version
```
(On Mac/Linux it might be `python3 --version` instead.)

1. Open the `backend` folder in VS Code, or a terminal
2. **Create a virtual environment** (keeps dependencies isolated — recommended but not strictly required):
   ```bash
   python -m venv venv
   ```
3. **Activate it:**
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

   You'll see `(venv)` appear at the start of your terminal line when it's active.
4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
5. **Create your `.env` file** — copy `.env.example`, rename the copy to `.env`, and fill it in:
   ```
   MONGODB_URI=mongodb+srv://youruser:yourpassword@cluster0.lsnkom9.mongodb.net/forno?appName=Cluster0
   PORT=4000
   FRONTEND_ORIGIN=http://127.0.0.1:5500
   ADMIN_KEY=pick-any-secret-word
   ```
6. **Run the server:**
   ```bash
   python app.py
   ```
   You should see Flask start up and print something like:
   ```
   * Running on http://0.0.0.0:4000
   ```

Leave this terminal running while you use the site.

> Note: every time you open a new terminal to work on this project, re-activate the virtual environment first (`venv\Scripts\activate` or `source venv/bin/activate`) before running `python app.py`.

---

## Part 3 — Run the website frontend

1. Open the `frontend` folder in VS Code
2. Right-click `index.html` → **Open with Live Server** (install the Live Server extension first if needed)
3. The site opens at `http://127.0.0.1:5500`
4. Scroll to **Reservations**, pick a table, fill the form, and submit
5. Check Compass or Atlas — a `reservations` collection should now appear in your `forno` database with your submitted document

If `FRONTEND_ORIGIN` in `.env` doesn't match the URL Live Server actually opens, update it and restart the backend.

---

## Part 4 — View reservations (admin page)

1. In the `backend` folder, open `admin.html` directly in your browser
2. Enter the `ADMIN_KEY` value you set in `.env`
3. Click **Load** — every reservation appears, with dropdowns to mark each Pending / Confirmed / Cancelled

Anyone with your `ADMIN_KEY` can view all reservations, so don't share that key publicly.

---

## Deploying so it's live on the internet (optional, later step)

1. **Backend** → deploy to [Render](https://render.com) or [Railway](https://railway.app) (free tiers available)
   - Push the `backend` folder to a GitHub repo
   - Set it up as a **Python** service, with start command `python app.py`
   - Add the same environment variables from your `.env` in their dashboard
   - You'll get a live URL like `https://forno-backend.onrender.com`
2. **Frontend** → update the `API_BASE_URL` constant near the bottom of `frontend/index.html` from `http://localhost:4000` to your live backend URL
3. Deploy the frontend with Netlify Drop or GitHub Pages

---

## Project structure
```
forno-fullstack/
├── frontend/
│   └── index.html          (the website)
└── backend/
    ├── app.py               (Flask API)
    ├── admin.html            (view/manage reservations)
    ├── requirements.txt
    ├── .env.example          (copy to .env and fill in)
    └── .gitignore
```

## API routes
- `GET /api/health` — check server + DB status
- `POST /api/reservations` — create a reservation (used by the website form)
- `GET /api/reservations?key=YOUR_ADMIN_KEY` — list all reservations
- `PATCH /api/reservations/<id>?key=YOUR_ADMIN_KEY` — update a reservation's status
