from flask import Flask, render_template, request, redirect, flash, session
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import webbrowser
from threading import Timer
import os

# ---------- CONFIG ----------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "password123"   # change this!
SECRET_KEY = "change_this_secret_key"
SCOPE = ["https://spreadsheets.google.com/feeds","https://www.googleapis.com/auth/drive"]
CREDS_FILE = "service_account.json"  # put your real service account JSON here
SHEET_NAME = "BookBuddies"           # change to your Google Sheet name (exact)

app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY

# ---------- GOOGLE SHEETS ----------
def save_to_google_sheet(data):
    # Simple helper to append a row to the first sheet.
    if not os.path.exists(CREDS_FILE):
        raise FileNotFoundError("service_account.json not found. Put your service account JSON in project root.")
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).sheet1
    sheet.append_row([
        data.get("donor_name",""),
        data.get("donor_email",""),
        data.get("donor_phone",""),
        data.get("address",""),
        data.get("book_title",""),
        data.get("book_author",""),
        data.get("book_condition",""),
        data.get("quantity","1"),
        data.get("pickup_or_dropoff","dropoff"),
        data.get("notes",""),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ])

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template("home.html")

@app.route('/donate', methods=['GET','POST'])
def donate():
    if request.method == 'POST':
        data = {
            "donor_name": request.form.get('donor_name'),
            "donor_email": request.form.get('donor_email'),
            "donor_phone": request.form.get('donor_phone'),
            "address": request.form.get('address'),
            "book_title": request.form.get('book_title'),
            "book_author": request.form.get('book_author'),
            "book_condition": request.form.get('book_condition'),
            "quantity": request.form.get('quantity'),
            "pickup_or_dropoff": request.form.get('pickup_or_dropoff'),
            "notes": request.form.get('notes')
        }
        try:
            save_to_google_sheet(data)
            flash("✅ Thank you! Your donation has been recorded.", "success")
        except Exception as e:
            flash(f"⚠️ Could not save to Google Sheets: {e}", "danger")
        return redirect('/donate')
    return render_template("donate.html")

@app.route('/admin', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form.get('username')
        pw = request.form.get('password')
        if user == ADMIN_USERNAME and pw == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect('/admin/dashboard')
        else:
            flash("❌ Invalid credentials", "danger")
            return redirect('/admin')
    return render_template("admin.html")

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect('/admin')
    # For security and simplicity, admin dashboard reads from Google Sheets live.
    try:
        if not os.path.exists(CREDS_FILE):
            raise FileNotFoundError("service_account.json not found.")
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
        client = gspread.authorize(creds)
        sheet = client.open(SHEET_NAME).sheet1
        rows = sheet.get_all_records()
    except Exception as e:
        flash(f"⚠️ Could not load donations from Google Sheets: {e}", "danger")
        rows = []
    return render_template("admin_dashboard.html", rows=rows)

@app.route('/admin/logout')
def admin_logout():
    session.pop('logged_in', None)
    return redirect('/')

# Auto-open browser on start
def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == "__main__":
    Timer(1, open_browser).start()
    app.run(debug=True)
