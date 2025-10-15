# BookBuddies - Ready-to-deploy Flask Project

This project is a ready-to-deploy Flask app for the **Book Buddies** CEP project.
It includes a Bootstrap front-end and Google Sheets integration (service account).

## Quick steps to run locally

1. Put your Google service account JSON file in the project root and name it `service_account.json`.
2. Share your target Google Sheet with the service account email (Editor).
3. Edit `app.py` and set `SHEET_NAME` to the exact name of your Google Sheet.
4. Create a Python virtualenv and install dependencies:
   ```
   python -m venv venv
   source venv/bin/activate   # (or venv\Scripts\activate on Windows)
   pip install -r requirements.txt
   ```
5. Run the app:
   ```
   python app.py
   ```
6. The app will automatically open a browser to `http://127.0.0.1:5000`.

## Notes
- Default admin credentials are set in `app.py`. Change them before deploying.
- Do NOT commit your `service_account.json` to public GitHub repositories.
