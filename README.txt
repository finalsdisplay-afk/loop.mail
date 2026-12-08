LOOP 3.0 — SOCIAL EMAIL + TRAVEL UNIVERSE
========================================

INSTALL / RUN (Windows)
1. Extract this ZIP into a NEW folder, e.g. Downloads\Loop3.
2. Open the folder, click the File Explorer address bar, type cmd, press Enter.
3. Run: python -m pip install -r requirements.txt
4. Run: python app.py
5. Visit http://127.0.0.1:5000
Keep the CMD window open while using Loop.

UPGRADING FROM LOOP 2.0
- Stop the old server with Ctrl+C.
- Extract Loop 3.0 into a NEW folder. Do not overwrite the old folder.
- Copy your old loop.db into the new folder if you want to keep your existing accounts,
  messages, bookings, cards and balances. The app performs additive database migrations.
- Start the new app with python app.py.

WHAT'S NEW
- Member profiles: display name, bio, and 3 avatar choices.
- Friends: send requests, accept/decline, and view your friends list.
- Admin control room: platform counts, member list, and inbox announcements.
- 30 airlines total (27 added) and 60 sample route directions.
- Loop Universe: 20 mini features including destination roulette, trivia, mood generator,
  decision dice, compliment machine, magic answers, community poll, focus timer, accent
  switcher, idea jar, secret phrase, airline picker, badge cabinet, soundtrack mood,
  puzzle, photo prompt, future postcard, bucket list, reaction test and confetti.
- Existing Loop inbox, cards, demo wallet, bookings and boarding passes remain.

ADMIN ACCESS
Admin access is not granted to every user. First register/login to your Loop account.
Stop the server with Ctrl+C, then run this command from the project folder:
  python app.py --make-admin yourusername@loop.com
Then restart normally:
  python app.py
Open http://127.0.0.1:5000/admin
Only grant admin to an account you control. Do not expose the local admin page to the
public internet without proper authentication, CSRF protection, HTTPS and hardening.

REAL EXTERNAL EMAIL (OPTIONAL SMTP)
Loop can send external email through an SMTP account when credentials are configured.
For Gmail, enable 2-Step Verification and create a Google App Password. Do NOT use your
normal Google password. In the same CMD window, set these environment variables before
starting Loop (replace the example values):
  set LOOP_SMTP_HOST=smtp.gmail.com
  set LOOP_SMTP_PORT=587
  set LOOP_SMTP_USER=youraddress@gmail.com
  set LOOP_SMTP_PASSWORD=your-16-character-app-password
  python app.py
External messages are sent from the configured SMTP mailbox. Replies will go to that
mailbox; Loop does not impersonate arbitrary sender addresses. Keep the App Password
private and never send it to anyone. These variables must be set again in a new CMD window.

IMPORTANT LIMITATIONS
- Flight routes, fares, bookings, boarding passes and Loop Credits are fictional demo data.
- The airline names are used only to make a personal project demo. Loop is not affiliated
  with any airline and does not sell actual tickets.
- Friend connections are within this local Loop installation only.
- SMTP is optional and requires a provider account and its permission to send mail.
- This is a local development project, not a production banking/email service. Before
  public deployment add CSRF protection, rate limits, email verification, secure secret
  management, production database, HTTPS, moderation and privacy controls.
