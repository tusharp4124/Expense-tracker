# Expense Tracker with Budget Alerts

A single-user Flask web app for recording expenses in INR, setting monthly budgets and visualising spending. SQLite stores expenses and a separate budget for each month. The app stores money as integer paise so budget comparisons are exact.

## Features

- Add, edit and delete expenses with a date, amount, description and category.
- Switch months to review expenses and set a budget for the selected month.
- See dashboard alerts at 80%, at the exact limit and when spending exceeds the limit.
- View a Chart.js category breakdown and daily spending chart for the selected month.

## Run locally

Install Python 3.10 or later and extract the ZIP. Open PowerShell or a terminal in the extracted `expense-tracker` folder.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app run
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m flask --app app run
```

Open <http://127.0.0.1:5000>. Flask creates `instance/expenses.sqlite3` on startup. Your browser needs internet access to load Chart.js from jsDelivr. Forms, alerts and history continue working when the chart script is unavailable. The project is intended for local use and has no login.

## Try the budget alerts

Set a budget of ₹1,000 and add expenses dated in the selected month.

| Total spending | Dashboard result |
| --- | --- |
| ₹799.99 | Below warning threshold |
| ₹800.00 | Warning with remaining budget |
| ₹1,000.00 | Budget reached |
| ₹1,000.01 | Budget exceeded by ₹0.01 |

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | Flask routes, input validation and budget calculations |
| `schema.sql` | SQLite tables and index |
| `templates/dashboard.html` | Dashboard and forms |
| `static/dashboard.js` | Chart.js charts and delete confirmation |
| `static/style.css` | Responsive dashboard styles |
| `requirements.txt` | Python dependency list |
