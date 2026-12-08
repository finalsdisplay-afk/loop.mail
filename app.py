from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, time, random, string, smtplib, sys
from email.message import EmailMessage
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("LOOP_SECRET", "replace-this-secret-before-deploying")
DB = os.path.join(os.path.dirname(__file__), "loop.db")

FLIGHTS = [
    (1, 'EgyptAir', 'Cairo', 'London', 450, 'MS'),
    (2, 'EgyptAir', 'Cairo', 'Dubai', 250, 'MS'),
    (3, 'Lufthansa', 'Cairo', 'Munich', 380, 'LH'),
    (4, 'Lufthansa', 'Cairo', 'Frankfurt', 350, 'LH'),
    (5, 'Emirates', 'Cairo', 'Dubai', 300, 'EK'),
    (6, 'Emirates', 'Cairo', 'New York', 800, 'EK'),
    (7, 'British Airways', 'London', 'New York', 720, 'BA'),
    (8, 'British Airways', 'New York', 'London', 662, 'BA'),
    (9, 'Air France', 'Paris', 'Cairo', 410, 'AF'),
    (10, 'Air France', 'Cairo', 'Paris', 377, 'AF'),
    (11, 'KLM', 'Amsterdam', 'Cairo', 390, 'KL'),
    (12, 'KLM', 'Cairo', 'Amsterdam', 358, 'KL'),
    (13, 'Qatar Airways', 'Doha', 'Bangkok', 560, 'QR'),
    (14, 'Qatar Airways', 'Bangkok', 'Doha', 515, 'QR'),
    (15, 'Turkish Airlines', 'Istanbul', 'Tokyo', 690, 'TK'),
    (16, 'Turkish Airlines', 'Tokyo', 'Istanbul', 634, 'TK'),
    (17, 'Singapore Airlines', 'Singapore', 'Sydney', 520, 'SQ'),
    (18, 'Singapore Airlines', 'Sydney', 'Singapore', 478, 'SQ'),
    (19, 'Etihad Airways', 'Abu Dhabi', 'Cairo', 280, 'EY'),
    (20, 'Etihad Airways', 'Cairo', 'Abu Dhabi', 257, 'EY'),
    (21, 'Saudia', 'Jeddah', 'London', 460, 'SV'),
    (22, 'Saudia', 'London', 'Jeddah', 423, 'SV'),
    (23, 'Royal Jordanian', 'Amman', 'Cairo', 190, 'RJ'),
    (24, 'Royal Jordanian', 'Cairo', 'Amman', 174, 'RJ'),
    (25, 'Oman Air', 'Muscat', 'Istanbul', 330, 'WY'),
    (26, 'Oman Air', 'Istanbul', 'Muscat', 303, 'WY'),
    (27, 'Kuwait Airways', 'Kuwait City', 'Cairo', 240, 'KU'),
    (28, 'Kuwait Airways', 'Cairo', 'Kuwait City', 220, 'KU'),
    (29, 'Gulf Air', 'Bahrain', 'Paris', 470, 'GF'),
    (30, 'Gulf Air', 'Paris', 'Bahrain', 432, 'GF'),
    (31, 'Air Canada', 'Toronto', 'London', 610, 'AC'),
    (32, 'Air Canada', 'London', 'Toronto', 561, 'AC'),
    (33, 'United Airlines', 'New York', 'Los Angeles', 380, 'UA'),
    (34, 'United Airlines', 'Los Angeles', 'New York', 349, 'UA'),
    (35, 'American Airlines', 'Dallas', 'Miami', 260, 'AA'),
    (36, 'American Airlines', 'Miami', 'Dallas', 239, 'AA'),
    (37, 'Delta Air Lines', 'Atlanta', 'Paris', 640, 'DL'),
    (38, 'Delta Air Lines', 'Paris', 'Atlanta', 588, 'DL'),
    (39, 'Qantas', 'Sydney', 'Singapore', 430, 'QF'),
    (40, 'Qantas', 'Singapore', 'Sydney', 395, 'QF'),
    (41, 'ANA', 'Tokyo', 'Singapore', 390, 'NH'),
    (42, 'ANA', 'Singapore', 'Tokyo', 358, 'NH'),
    (43, 'Japan Airlines', 'Tokyo', 'London', 760, 'JL'),
    (44, 'Japan Airlines', 'London', 'Tokyo', 699, 'JL'),
    (45, 'Cathay Pacific', 'Hong Kong', 'Dubai', 490, 'CX'),
    (46, 'Cathay Pacific', 'Dubai', 'Hong Kong', 450, 'CX'),
    (47, 'Thai Airways', 'Bangkok', 'Frankfurt', 680, 'TG'),
    (48, 'Thai Airways', 'Frankfurt', 'Bangkok', 625, 'TG'),
    (49, 'Malaysia Airlines', 'Kuala Lumpur', 'Tokyo', 410, 'MH'),
    (50, 'Malaysia Airlines', 'Tokyo', 'Kuala Lumpur', 377, 'MH'),
    (51, 'Air India', 'Delhi', 'London', 530, 'AI'),
    (52, 'Air India', 'London', 'Delhi', 487, 'AI'),
    (53, 'Iberia', 'Madrid', 'Buenos Aires', 810, 'IB'),
    (54, 'Iberia', 'Buenos Aires', 'Madrid', 745, 'IB'),
    (55, 'Swiss', 'Zurich', 'New York', 700, 'LX'),
    (56, 'Swiss', 'New York', 'Zurich', 644, 'LX'),
    (57, 'Austrian Airlines', 'Vienna', 'Cairo', 360, 'OS'),
    (58, 'Austrian Airlines', 'Cairo', 'Vienna', 331, 'OS'),
    (59, 'Ethiopian Airlines', 'Addis Ababa', 'Dubai', 310, 'ET'),
    (60, 'Ethiopian Airlines', 'Dubai', 'Addis Ababa', 285, 'ET'),
]

AUTO_MAIL = [
    ("offers@egyptair.com", "EgyptAir", "A little inspiration for your next trip", "Explore our sample routes and plan your next adventure."),
    ("news@lufthansa.com", "Lufthansa", "Your travel inspiration", "Discover destinations and travel ideas in this Loop demo."),
    ("updates@emirates.com", "Emirates", "Your next journey starts here", "Take a look at our sample routes in Loop Travel."),
    ("card@loop.com", "Loop Card", "Your Loop account update", "Your demo Loop Credits account is ready to use."),
    ("hello@loop.com", "Loop Team", "Welcome to Loop", "Thanks for being part of the Loop community."),
]

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          email TEXT UNIQUE NOT NULL,
          password TEXT NOT NULL,
          balance INTEGER NOT NULL DEFAULT 1000,
          last_auto REAL NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS messages(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          sender TEXT NOT NULL, recipient TEXT NOT NULL, subject TEXT NOT NULL,
          body TEXT NOT NULL, folder TEXT NOT NULL, created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS bookings(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          reference TEXT NOT NULL, airline TEXT NOT NULL, origin TEXT NOT NULL,
          destination TEXT NOT NULL, passenger TEXT NOT NULL, price INTEGER NOT NULL,
          created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS transactions(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          description TEXT NOT NULL, amount INTEGER NOT NULL, created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cards(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          nickname TEXT NOT NULL, last4 TEXT NOT NULL, color TEXT NOT NULL DEFAULT 'violet',
          frozen INTEGER NOT NULL DEFAULT 0, spending_limit INTEGER NOT NULL DEFAULT 1000,
          is_default INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL
        );
        """)
        # Social and moderation tables are additive migrations for existing Loop databases.
        cols = {r[1] for r in c.execute("PRAGMA table_info(users)")}
        for name, decl in [("display_name", "TEXT NOT NULL DEFAULT ''"), ("bio", "TEXT NOT NULL DEFAULT ''"),
                           ("avatar", "TEXT NOT NULL DEFAULT 'comet'"), ("is_admin", "INTEGER NOT NULL DEFAULT 0")]:
            if name not in cols: c.execute(f"ALTER TABLE users ADD COLUMN {name} {decl}")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS friendships(
          id INTEGER PRIMARY KEY AUTOINCREMENT, requester INTEGER NOT NULL, addressee INTEGER NOT NULL,
          status TEXT NOT NULL DEFAULT 'pending', created REAL NOT NULL, UNIQUE(requester,addressee));
        CREATE TABLE IF NOT EXISTS announcements(
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL, created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS user_events(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, event TEXT NOT NULL, points INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL);
        """)

init_db()

# Add a starter virtual card to accounts created by earlier versions.
def ensure_cards(uid):
    with connect() as c:
        if not c.execute("SELECT 1 FROM cards WHERE user_id=? LIMIT 1", (uid,)).fetchone():
            c.execute("INSERT INTO cards(user_id,nickname,last4,color,frozen,spending_limit,is_default,created) VALUES(?,?,?,?,?,?,?,?)",
                      (uid, "Loop Everyday", "2048", "violet", 0, 2500, 1, time.time()))

@app.template_filter("datefmt")
def datefmt(ts):
    return time.strftime("%b %d · %H:%M", time.localtime(ts))

def user_now():
    if "uid" not in session:
        return None
    with connect() as c:
        return c.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()

def protected(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not user_now():
            return redirect(url_for("home"))
        return fn(*args, **kwargs)
    return wrapped

def add_mail(uid, sender, recipient, subject, body, folder):
    with connect() as c:
        c.execute("""INSERT INTO messages(user_id,sender,recipient,subject,body,folder,created)
                     VALUES(?,?,?,?,?,?,?)""",
                  (uid, sender, recipient, subject, body, folder, time.time()))

@app.route("/")
def home():
    if user_now():
        return redirect(url_for("dashboard"))
    return render_template("home.html")

@app.post("/register")
def register():
    username = request.form.get("username", "").strip().lower()
    password = request.form.get("password", "")
    if not username.isalnum() or len(username) < 3:
        flash("Use at least 3 letters or numbers for your username.", "error")
        return redirect(url_for("home"))
    if len(password) < 6:
        flash("Your password needs at least 6 characters.", "error")
        return redirect(url_for("home"))
    email = username + "@loop.com"
    try:
        with connect() as c:
            avatar = random.choice(["comet", "pilot", "fox"])
            cur = c.execute("INSERT INTO users(email,password,balance,display_name,avatar) VALUES(?,?,1000,?,?)",
                            (email, generate_password_hash(password), username.title(), avatar))
            uid = cur.lastrowid
            c.execute("INSERT INTO transactions(user_id,description,amount,created) VALUES(?,?,?,?)",
                      (uid, "Welcome bonus", 1000, time.time()))
        session["uid"] = uid
        flash("Your Loop account is ready. 1,000 demo credits added!", "success")
        return redirect(url_for("dashboard"))
    except sqlite3.IntegrityError:
        flash("That @loop.com address is already registered.", "error")
        return redirect(url_for("home"))

@app.post("/login")
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    with connect() as c:
        u = c.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not u or not check_password_hash(u["password"], password):
        flash("Email or password is incorrect.", "error")
        return redirect(url_for("home"))
    session["uid"] = u["id"]
    return redirect(url_for("dashboard"))

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.get("/dashboard")
@protected
def dashboard():
    u = user_now()
    with connect() as c:
        recent = c.execute("SELECT * FROM messages WHERE user_id=? ORDER BY created DESC LIMIT 5",
                           (u["id"],)).fetchall()
        trips = c.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY created DESC LIMIT 3",
                          (u["id"],)).fetchall()
        count = c.execute("SELECT COUNT(*) FROM messages WHERE user_id=? AND folder='inbox'",
                          (u["id"],)).fetchone()[0]
    return render_template("dashboard.html", user=u, recent=recent, trips=trips, count=count)

@app.get("/mail")
@protected
def mail():
    u = user_now()
    folder = request.args.get("folder", "inbox")
    if folder not in ("inbox", "sent"):
        folder = "inbox"
    with connect() as c:
        rows = c.execute("SELECT * FROM messages WHERE user_id=? AND folder=? ORDER BY created DESC",
                         (u["id"], folder)).fetchall()
    return render_template("mail.html", user=u, rows=rows, folder=folder)

@app.get("/compose")
@protected
def compose():
    return render_template("compose.html", user=user_now())

@app.post("/send")
@protected
def send():
    u = user_now()
    recipient = request.form.get("recipient", "").strip()
    subject = request.form.get("subject", "").strip()
    body = request.form.get("body", "").strip()
    if "@" not in recipient or "." not in recipient.rsplit("@", 1)[-1] or not subject or not body:
        flash("Enter a valid email, subject and message.", "error")
        return redirect(url_for("compose"))
    external = not recipient.lower().endswith("@loop.com")
    delivered = False
    if external and all(os.environ.get(k) for k in ("LOOP_SMTP_HOST", "LOOP_SMTP_USER", "LOOP_SMTP_PASSWORD")):
        try:
            msg = EmailMessage(); msg["Subject"] = subject; msg["From"] = os.environ["LOOP_SMTP_USER"]
            msg["To"] = recipient; msg.set_content(body)
            with smtplib.SMTP(os.environ.get("LOOP_SMTP_HOST", "smtp.gmail.com"), int(os.environ.get("LOOP_SMTP_PORT", "587"))) as server:
                server.starttls(); server.login(os.environ["LOOP_SMTP_USER"], os.environ["LOOP_SMTP_PASSWORD"]); server.send_message(msg)
            delivered = True
        except Exception as exc:
            flash("External email could not be delivered. Check your SMTP settings: " + str(exc)[:140], "error")
            return redirect(url_for("compose"))
    add_mail(u["id"], u["email"], recipient, subject, body, "sent")
    with connect() as c:
        target = c.execute("SELECT id FROM users WHERE email=?", (recipient.lower(),)).fetchone()
    if target: add_mail(target["id"], u["email"], recipient, subject, body, "inbox")
    if external and delivered: flash("Email delivered through your configured SMTP provider.", "success")
    elif external: flash("Saved to Sent. Add SMTP settings to enable real external delivery.", "success")
    else: flash("Loop message sent.", "success")
    return redirect(url_for("mail", folder="sent"))

@app.get("/api/poll")
@protected
def poll():
    u = user_now()
    now = time.time()
    created = False
    with connect() as c:
        row = c.execute("SELECT last_auto FROM users WHERE id=?", (u["id"],)).fetchone()
        if now - row["last_auto"] >= 60:
            sender, brand, subject, body = random.choice(AUTO_MAIL)
            c.execute("UPDATE users SET last_auto=? WHERE id=?", (now, u["id"]))
            c.execute("""INSERT INTO messages(user_id,sender,recipient,subject,body,folder,created)
                         VALUES(?,?,?,?,?,?,?)""",
                      (u["id"], sender, u["email"], subject, body, "inbox", now))
            created = True
        n = c.execute("SELECT COUNT(*) FROM messages WHERE user_id=? AND folder='inbox'",
                      (u["id"],)).fetchone()[0]
    return jsonify(new_email=created, inbox_count=n)

@app.get("/card")
@protected
def card():
    u = user_now()
    ensure_cards(u["id"])
    with connect() as c:
        cards = c.execute("SELECT * FROM cards WHERE user_id=? ORDER BY is_default DESC,id", (u["id"],)).fetchall()
        rows = c.execute("SELECT * FROM transactions WHERE user_id=? ORDER BY created DESC LIMIT 15",
                         (u["id"],)).fetchall()
    return render_template("card.html", user=u, rows=rows, cards=cards)

@app.post("/cards/create")
@protected
def create_card():
    u = user_now(); ensure_cards(u["id"])
    nickname = request.form.get("nickname", "").strip()[:24] or "My Loop Card"
    color = request.form.get("color", "violet")
    if color not in ("violet", "midnight", "ocean", "sunset"): color = "violet"
    last4 = "".join(random.choices(string.digits, k=4))
    with connect() as c:
        c.execute("INSERT INTO cards(user_id,nickname,last4,color,frozen,spending_limit,is_default,created) VALUES(?,?,?,?,0,1000,0,?)",
                  (u["id"], nickname, last4, color, time.time()))
    flash("Your new virtual demo card is ready.", "success")
    return redirect(url_for("card"))

@app.post("/cards/action")
@protected
def card_action():
    u=user_now(); ensure_cards(u["id"])
    cid=request.form.get("card_id", type=int); action=request.form.get("action")
    with connect() as c:
        cardrow=c.execute("SELECT * FROM cards WHERE id=? AND user_id=?",(cid,u["id"])).fetchone()
        if not cardrow:
            flash("Card not found.","error")
        elif action == "freeze":
            c.execute("UPDATE cards SET frozen=? WHERE id=? AND user_id=?",(0 if cardrow["frozen"] else 1,cid,u["id"]))
            flash("Card status updated.","success")
        elif action == "default":
            c.execute("UPDATE cards SET is_default=0 WHERE user_id=?",(u["id"],))
            c.execute("UPDATE cards SET is_default=1 WHERE id=? AND user_id=?",(cid,u["id"]))
            flash("Default card updated.","success")
        elif action == "limit":
            amount=request.form.get("spending_limit",type=int)
            if amount and 1 <= amount <= 100000: c.execute("UPDATE cards SET spending_limit=? WHERE id=? AND user_id=?",(amount,cid,u["id"]))
            flash("Demo spending limit saved.","success")
        elif action == "rename":
            name=request.form.get("nickname", "My Loop Card").strip()[:24]
            if name: c.execute("UPDATE cards SET nickname=? WHERE id=? AND user_id=?",(name,cid,u["id"]))
            flash("Card name updated.","success")
    return redirect(url_for("card"))

@app.get("/transactions.csv")
@protected
def transactions_csv():
    import csv, io
    u=user_now()
    with connect() as c: rows=c.execute("SELECT description,amount,created FROM transactions WHERE user_id=? ORDER BY created DESC",(u["id"],)).fetchall()
    output=io.StringIO(); writer=csv.writer(output); writer.writerow(["Description","Amount (demo credits)","Date"])
    for r in rows: writer.writerow([r["description"],r["amount"],time.strftime("%Y-%m-%d %H:%M",time.localtime(r["created"]))])
    from flask import Response
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition":"attachment; filename=loop-activity.csv"})

@app.get("/features")
@protected
def features():
    return render_template("features.html", user=user_now())

@app.post("/deposit")
@protected
def deposit():
    u = user_now()
    try:
        amount = int(request.form.get("amount", "0"))
    except ValueError:
        amount = 0
    if amount < 1 or amount > 100000:
        flash("Enter an amount between 1 and 100,000 demo credits.", "error")
    else:
        with connect() as c:
            c.execute("UPDATE users SET balance=balance+? WHERE id=?", (amount, u["id"]))
            c.execute("INSERT INTO transactions(user_id,description,amount,created) VALUES(?,?,?,?)",
                      (u["id"], "Demo credits added", amount, time.time()))
        add_mail(u["id"], "card@loop.com", u["email"], "Loop credits added",
                 f"{amount:,} demo Loop Credits were added to your balance.", "inbox")
        flash("Demo credits added.", "success")
    return redirect(url_for("card"))

@app.get("/travel")
@protected
def travel():
    return render_template("travel.html", user=user_now(), flights=FLIGHTS)

@app.post("/book")
@protected
def book():
    u = user_now()
    try:
        fid = int(request.form.get("flight_id", "0"))
    except ValueError:
        fid = 0
    flight = next((f for f in FLIGHTS if f[0] == fid), None)
    passenger = request.form.get("passenger", "").strip()
    if not flight or not passenger:
        flash("Select a flight and enter the passenger name.", "error")
        return redirect(url_for("travel"))
    if u["balance"] < flight[4]:
        flash("Not enough demo credits. Add credits in Loop Card.", "error")
        return redirect(url_for("travel"))
    ref = "LP" + "".join(random.choices(string.ascii_uppercase + string.digits, k=7))
    with connect() as c:
        c.execute("UPDATE users SET balance=balance-? WHERE id=?", (flight[4], u["id"]))
        c.execute("""INSERT INTO bookings(user_id,reference,airline,origin,destination,passenger,price,created)
                     VALUES(?,?,?,?,?,?,?,?)""",
                  (u["id"], ref, flight[1], flight[2], flight[3], passenger, flight[4], time.time()))
        c.execute("INSERT INTO transactions(user_id,description,amount,created) VALUES(?,?,?,?)",
                  (u["id"], f"{flight[1]} demo booking · {flight[3]}", -flight[4], time.time()))
    add_mail(u["id"], "bookings@loop.com", u["email"], "Your simulated flight is confirmed",
             f"Passenger: {passenger}\\nAirline: {flight[1]}\\nRoute: {flight[2]} → {flight[3]}\\nReference: {ref}\\nFare: {flight[4]} Loop Credits.\\n\\nThis is not a real airline ticket.",
             "inbox")
    flash(f"Demo booking confirmed · reference {ref}.", "success")
    return redirect(url_for("bookings"))

@app.get("/bookings")
@protected
def bookings():
    u = user_now()
    with connect() as c:
        rows = c.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY created DESC",
                         (u["id"],)).fetchall()
    return render_template("bookings.html", user=u, rows=rows)


AVATARS = {"comet":"☄️", "pilot":"🧑‍✈️", "fox":"🦊"}
@app.get("/profile")
@protected
def profile():
    u=user_now(); return render_template("profile.html", user=u, avatars=AVATARS)

@app.post("/profile/save")
@protected
def profile_save():
    u=user_now(); name=request.form.get("display_name","").strip()[:32]; bio=request.form.get("bio","").strip()[:180]
    avatar=request.form.get("avatar","comet")
    if avatar not in AVATARS: avatar="comet"
    if not name: name=u["email"].split("@")[0].title()
    with connect() as c: c.execute("UPDATE users SET display_name=?,bio=?,avatar=? WHERE id=?",(name,bio,avatar,u["id"]))
    flash("Your Loop profile has been updated!", "success"); return redirect(url_for("profile"))

@app.get("/friends")
@protected
def friends():
    u=user_now()
    with connect() as c:
        incoming=c.execute("SELECT f.id,f.created,u.id AS uid,u.email,u.display_name,u.avatar FROM friendships f JOIN users u ON u.id=f.requester WHERE f.addressee=? AND f.status='pending' ORDER BY f.created DESC",(u["id"],)).fetchall()
        outgoing=c.execute("SELECT u.email,u.display_name FROM friendships f JOIN users u ON u.id=f.addressee WHERE f.requester=? AND f.status='pending'",(u["id"],)).fetchall()
        pals=c.execute("SELECT u.id,u.email,u.display_name,u.avatar FROM friendships f JOIN users u ON u.id=CASE WHEN f.requester=? THEN f.addressee ELSE f.requester END WHERE (f.requester=? OR f.addressee=?) AND f.status='accepted'",(u["id"],u["id"],u["id"])).fetchall()
    return render_template("friends.html",user=u,incoming=incoming,outgoing=outgoing,pals=pals)

@app.post("/friends/request")
@protected
def friend_request():
    u=user_now(); email=request.form.get("email","").strip().lower()
    with connect() as c:
        target=c.execute("SELECT id FROM users WHERE email=?",(email,)).fetchone()
        if not target or target["id"]==u["id"]: flash("That Loop member could not be found.","error")
        else:
            try:
                c.execute("INSERT INTO friendships(requester,addressee,status,created) VALUES(?,?, 'pending',?)",(u["id"],target["id"],time.time()))
                flash("Friend request sent!", "success")
            except sqlite3.IntegrityError: flash("A request already exists or you are already friends.","error")
    return redirect(url_for("friends"))

@app.post("/friends/respond")
@protected
def friend_respond():
    u=user_now(); fid=request.form.get("friendship_id",type=int); action=request.form.get("action")
    with connect() as c:
        row=c.execute("SELECT * FROM friendships WHERE id=? AND addressee=? AND status='pending'",(fid,u["id"])).fetchone()
        if row:
            if action=="accept": c.execute("UPDATE friendships SET status='accepted' WHERE id=?",(fid,)); flash("You are now Loop friends!", "success")
            else: c.execute("DELETE FROM friendships WHERE id=?",(fid,)); flash("Request declined.","success")
    return redirect(url_for("friends"))

@app.get("/admin")
@protected
def admin():
    u=user_now()
    if not u["is_admin"]: flash("Admin access is restricted.","error"); return redirect(url_for("dashboard"))
    with connect() as c:
        users=c.execute("SELECT id,email,display_name,is_admin,balance FROM users ORDER BY id DESC LIMIT 100").fetchall()
        stats={"users":c.execute("SELECT COUNT(*) FROM users").fetchone()[0],"messages":c.execute("SELECT COUNT(*) FROM messages").fetchone()[0],"bookings":c.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],"friends":c.execute("SELECT COUNT(*) FROM friendships WHERE status='accepted'").fetchone()[0]}
    return render_template("admin.html",user=u,users=users,stats=stats)

@app.post("/admin/announce")
@protected
def admin_announce():
    u=user_now()
    if not u["is_admin"]: return redirect(url_for("dashboard"))
    title=request.form.get("title","").strip()[:80]; body=request.form.get("body","").strip()[:1000]
    if title and body:
        with connect() as c:
            c.execute("INSERT INTO announcements(title,body,created) VALUES(?,?,?)",(title,body,time.time()))
            members=c.execute("SELECT id,email FROM users").fetchall()
        for m in members: add_mail(m["id"],"Loop Admin <admin@loop.com>",m["email"],title,body,"inbox")
        flash("Announcement delivered to Loop inboxes.","success")
    return redirect(url_for("admin"))

@app.get("/universe")
@protected
def universe():
    u=user_now()
    with connect() as c:
        points=c.execute("SELECT COALESCE(SUM(points),0) FROM user_events WHERE user_id=?",(u["id"],)).fetchone()[0]
        recent=c.execute("SELECT event,points,created FROM user_events WHERE user_id=? ORDER BY created DESC LIMIT 8",(u["id"],)).fetchall()
    return render_template("universe.html",user=u,points=points,recent=recent,airline_count=30)

@app.post("/universe/claim")
@protected
def universe_claim():
    u=user_now(); challenge=request.form.get("challenge","Daily explorer")[:60]
    with connect() as c:
        today=time.strftime("%Y-%m-%d",time.localtime())
        done=c.execute("SELECT 1 FROM user_events WHERE user_id=? AND event=? AND date(created,'unixepoch','localtime')=?",(u["id"],challenge,today)).fetchone()
        if done: flash("You already claimed this challenge today.","error")
        else:
            c.execute("INSERT INTO user_events(user_id,event,points,created) VALUES(?,?,25,?)",(u["id"],challenge,time.time()))
            flash("Challenge complete! +25 Loop XP", "success")
    return redirect(url_for("universe"))

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--make-admin":
        email=sys.argv[2].strip().lower()
        with connect() as c:
            cur=c.execute("UPDATE users SET is_admin=1 WHERE email=?",(email,))
            print("Admin access granted." if cur.rowcount else "Account not found. Register first, then run this command.")
        raise SystemExit(0)
    app.run(debug=True)
