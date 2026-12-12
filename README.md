# CampusFind — College Campus Lost & Found Portal

## Project Introduction
**CampusFind** is a full-stack web application designed for college campuses to help students and staff report, search, and recover lost and found belongings. It combines a responsive Bootstrap 5 interface with a Python Flask backend, MySQL database, Google Maps JavaScript API, and the Browser Geolocation API.

## Problem Statement
On large college campuses, lost items such as ID cards, laptops, wallets, keys, and books are frequently misplaced. Traditional notice boards or word-of-mouth channels are slow, disorganized, and lack location context or secure ownership verification. CampusFind centralizes lost and found reporting with last-seen map pins, automated item matching, and admin-verified ownership claims.

## Project Features
- **Authentication & Role-Based Access Control**: Student registration, login (Email or USN), password hashing, session management, and a separate Admin Control Panel.
- **Student Dashboard**: Live MySQL statistics (Lost, Found, Recovered), recent reports, notifications, responsive sidebar, and Light/Dark mode.
- **Report Lost & Found Items**: Image upload with live preview, Browser Geolocation API ("Get Current Location"), and interactive Google Maps marker selection.
- **Campus Live Map**: Interactive map centered on the college campus with color-coded markers (Red = Lost, Green = Found), category/type filters, and Google Maps directions.
- **Search & Smart Matching**: Multi-filter search (name, category, type, location, date) and a matching engine that scores lost/found pairs.
- **Secure Claim & Recovery Workflow**: Private identifying details, admin ownership verification, status tracking (`Open`, `Claim Requested`, `Verified`, `Returned`), and in-app notifications.

## Technologies Used
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons
- **Backend**: Python 3, Flask, Werkzeug
- **Database**: MySQL (`mysql-connector-python`)
- **Maps & Location**: Google Maps JavaScript API, Browser Geolocation API

## Installation & How to Run

### 1. Create Virtual Environment & Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables
```bash
cp .env.example .env
```
Update `.env` with your MySQL credentials (`MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`), `SECRET_KEY`, `GOOGLE_MAPS_API_KEY`, and `CAMPUS_CENTER_LAT` / `CAMPUS_CENTER_LNG`.

### 3. Initialize MySQL Database
```bash
mysql -u root -p < database/schema.sql
```

### 4. Run the Application
```bash
python3 app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Team Members & Responsibilities

| Member | Role | GitHub Username | Responsibilities |
| :--- | :--- | :--- | :--- |
| **Member 1** | Frontend Developer | `mallappadodli93-rgb` | HTML, CSS & JavaScript, UI/UX design, responsive web design, homepage & dashboard, frontend functionality |
| **Member 2** | Backend Developer | `malaanandd07git` | Backend development, API integration, server-side functionality, authentication, application logic |
| **Member 3** | Database Developer | `maleshmosalagi03` | Database design, database connections, tables & schema, CRUD operations, data management |
| **Member 4** | Testing & Development | `mallikarjunmm070-ux` | Application testing, bug fixing, feature improvements, code integration, README documentation |

## Contribution Guidelines
1. Always set your own `git config user.name` and verified GitHub `git config user.email` before committing.
2. Stage only the files you worked on (`git add <files>`).
3. Write clear, descriptive commit messages (e.g., `Frontend: Developed responsive user interface`).
4. Never commit `.env`, `venv/`, or sensitive credentials.
5. Never force-push (`git push --force`) to `main`.
