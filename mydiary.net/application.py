from cs50 import SQL
from flask import Flask, redirect, render_template, request, session, flash, url_for
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import loggedin
from cachelib.file import FileSystemCache
from pathlib import Path
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("MYDIARY_DATA_DIR", str(BASE_DIR / "instance"))).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASE = DATA_DIR / "diary.db"
# Initialize only the local demo database, never the historical tracked database.
with sqlite3.connect(DATABASE) as connection:
    connection.executescript((BASE_DIR / "schema.sql").read_text())

app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SESSION_TYPE"] = "cachelib"
app.config["SESSION_CACHELIB"] = FileSystemCache(str(DATA_DIR / "sessions"))
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
Session(app)

db = SQL(f"sqlite:///{DATABASE.as_posix()}")

@app.route("/")
@loggedin
def index():
    data = db.execute("SELECT * from users WHERE id = ?", session["user_id"])
    random = db.execute("SELECT * from diaries WHERE private = ? ORDER BY RANDOM() LIMIT 5", 1)
    return render_template("home.html", data=data, random=random)

@app.route("/settings", methods=["GET", "POST"])
@loggedin
def settings():
    if request.method == "POST":
        requesteddiaries = request.form.get("selector")
        db.execute("UPDATE diaries SET private = ? WHERE creator_id = ? AND diaryid = ?", 0, session["user_id"], requesteddiaries)
        flash(u'Successfully privatized diary!', 'primary')
        return redirect("/settings")
    else:
        privatetables = db.execute("SELECT * FROM diaries WHERE creator_id = ? AND private = ?", session["user_id"], 0)
        publictables = db.execute("SELECT * FROM diaries WHERE creator_id = ? AND private = ?", session["user_id"], 1)
        data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"]) 
        privacy = db.execute("SELECT private FROM users WHERE id = ?", session["user_id"])
        value = privacy[0]["private"]
        return render_template("settings.html", privatetables=privatetables, publictables=publictables, value=value, data=data)

@app.route("/public", methods=["POST"])
@loggedin
def public():
    if request.method == "POST":
        requesteddiaries1 = request.form.get("selector2")
        db.execute("UPDATE diaries SET private = ? WHERE creator_id = ? AND diaryid = ?", 1, session["user_id"], requesteddiaries1)
        flash(u'Successfully make diary public!', 'primary')
        return redirect("/settings")

@app.route("/login", methods=["GET", "POST"])
def login():
    
    session.clear()
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if not username:
            flash(u'Please insert a username to login.', 'danger')
            return render_template("login.html", username=username)
            
        if not password:
            flash(u'Please insert a password to login.', 'danger')
            return render_template("login.html", username=username)
            
        select = db.execute("SELECT * FROM users WHERE name = ?", username)
        
        if len(select) != 1 or not check_password_hash(select[0]["password"], password):
           flash(u'Invalid username and/or password. Please try again.', 'danger')
           return render_template("login.html")
           
        session["user_id"] = select[0]["id"]
        
        return redirect("/")
    else:
        return render_template("login.html")
        
@app.route("/logout")
def logout():
    session.clear()
    
    return redirect("/")
        
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm = request.form.get("passwordagain")
        date = datetime.now().strftime('%d/%m/%Y')
        
        if not username:
            flash(u'Please type in your username before registering.', 'danger')
            return render_template("register.html", username=username, password=password)
            
        if not password:
            flash(u'Please type in your password before registering.', 'danger')
            return render_template("register.html", username=username, password=password)
            
        if confirm != password:
            flash('Sorry! Your confirmation password does not match the password you set up! Please try again!')
            return render_template("register.html", username=username, password=password)
            
        newpassword = generate_password_hash(password, method='pbkdf2:sha256', salt_length=8)
        
        rows = db.execute("SELECT * FROM users WHERE name = ?", username)
        
        if len(rows) != 0:
            flash('The selected username already matches with another person. Please select a new one.')
            return render_template("register.html")
        else:
            db.execute("INSERT INTO users (name, password, date) VALUES (?, ?, ?)", username, newpassword, date)
        
        flash(u'Successfully registered a new account!', 'primary')    
        return render_template("login.html")
    else:
        return render_template("register.html")
        
@app.route("/create", methods=["GET", "POST"])
@loggedin
def create():
    if request.method == "POST":
        title = request.form.get("title")
        body = request.form.get("body1")
        body2 = request.form.get("body2")
        body3 = request.form.get("body3")
        body4 = request.form.get("body4")
        body5 = request.form.get("body5")
        day = datetime.now().strftime('%d/%m/%Y')
        row = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
        name = row[0]["name"]
        row2 = db.execute("SELECT * from diaries WHERE title = ?", title)
        titles = db.execute("SELECT * from diaries WHERE creator_id = ?", session["user_id"])
        row3 = db.execute("SELECT private FROM users WHERE id = ?", session["user_id"])
        privacy = row3[0]["private"]
        data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
        listoftitles = []
        
        if not title:
            flash(u'Missing diary title, please insert one.', 'danger')
            return render_template("create.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
            
        if not body or not body2:
            flash(u'Missing content in required box, please fill the missing ones.', 'danger')
            return render_template("create.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
            
        if len(body3) > 0:
            if len(body3) < 50 or len(body3) > 600:
                flash(u'Paragraph 3 has either less than 50 words or more than 600 words. Please keep word limit in between those numbers.', 'danger')
                return render_template("create.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
                
        if len(body4) > 0:
            if len(body4) < 50 or len(body4) > 600:
                flash(u'Paragraph 4 has either less than 50 words or more than 600 words. Please keep word limit in between those numbers.', 'danger')
                return render_template("create.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
                
        if len(body5) > 0:
            if len(body5) < 50 or len(body5) > 600:
                flash(u'Paragraph 5 has either less than 50 words or more than 600 words. Please keep word limit in between those numbers.', 'danger')
                return render_template("create.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
            
        for i in range(len(titles)):
            listoftitles.append(titles[i]['title'])
        
        for j in range(len(listoftitles)):
            if title.lower() == listoftitles[j].lower():
                flash(u'You have already created another diary with the same name. Please select another title.', 'danger')
                return render_template("create.html", body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
        
        if privacy == 1:
            db.execute("INSERT INTO diaries (creator_id, title, paragraph1, paragraph2, paragraph3, paragraph4, paragraph5, creationdate, private, name) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", session["user_id"], title, body, body2, body3, body4, body5, day, 1, name)
        elif privacy == 0:
            db.execute("INSERT INTO diaries (creator_id, title, paragraph1, paragraph2, paragraph3, paragraph4, paragraph5, creationdate, private, name) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", session["user_id"], title, body, body2, body3, body4, body5, day, 0, name)
            
        diarycount = data[0]["diaries"]
        totalcount = data[0]["totaldiary"]
        diaries = db.execute("SELECT * from diaries WHERE creator_id = ? ORDER BY diaryid DESC", session["user_id"])
        db.execute("UPDATE users SET diaries = ? WHERE id = ?", diarycount + 1, session["user_id"])
        db.execute("UPDATE users SET totaldiary = ? WHERE id = ?", totalcount + 1, session["user_id"])
        flash(u'Diary successfully uploaded', 'primary')
        return redirect("/mydiaries")
    else:
        data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"]) 
        return render_template("create.html", data=data)
        
@app.route("/mydiaries")
@loggedin
def mydiaries():
    data = db.execute("SELECT * from users WHERE id = ?", session["user_id"])
    diaries = db.execute("SELECT * from diaries WHERE creator_id = ? ORDER BY diaryid DESC", session["user_id"])
    return render_template("userdiaries.html", data=data, diaries=diaries)
        
@app.route("/view")
@loggedin
def view():
    diaryid = request.args['id']
    diary = db.execute("SELECT * FROM diaries WHERE diaryid = ?", diaryid)
    data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    creator = diary[0]["creator_id"]
    viewer = session["user_id"]
    return render_template("view.html", diary=diary, creator=creator, viewer=viewer, data=data)
    
@app.route("/delete")
@loggedin
def delete():
    diaryid = request.args['id']
    data = db.execute("SELECT * from users WHERE id = ?", session["user_id"])
    diarycount = data[0]["diaries"]
    db.execute("DELETE FROM diaries WHERE diaryid = ?", diaryid)
    db.execute("UPDATE users SET diaries = ? WHERE id = ?", diarycount - 1, session["user_id"])
    flash(u'Diary successfully deleted!', 'primary')
    return redirect("/mydiaries")
    
@app.route("/edit", methods=["GET", "POST"])
@loggedin
def edit():
    if request.method == "POST":
        diaryid = request.args['id']
        title = request.form.get("title")
        body = request.form.get("body1")
        body2 = request.form.get("body2")
        body3 = request.form.get("body3")
        body4 = request.form.get("body4")
        body5 = request.form.get("body5")
        row = db.execute("SELECT * from diaries WHERE creator_id = ? AND diaryid != ?", session["user_id"], diaryid)
        data = db.execute("SELECT name FROM users WHERE id = ?", session["user_id"])
        listoftitles = []
        
        for i in range(len(row)):
            listoftitles.append(row[i]['title'])
        
        if not title:
            flash(u'Missing diary title, please insert one.', 'danger')
            return render_template("edit.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
            
        if not body or not body2:
            flash(u'Missing content in required box, please fill the missing ones.', 'danger')
            return render_template("edit.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
            
        if len(body3) > 0:
            if len(body3) < 50 or len(body3) > 600:
                flash(u'Paragraph 3 has either less than 50 words or more than 600 words. Please keep word limit in between those numbers.', 'danger')
                return render_template("edit.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
                
        if len(body4) > 0:
            if len(body4) < 50 or len(body4) > 600:
                flash(u'Paragraph 4 has either less than 50 words or more than 600 words. Please keep word limit in between those numbers.', 'danger')
                return render_template("edit.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
                
        if len(body5) > 0:
            if len(body5) < 50 or len(body5) > 600:
                flash(u'Paragraph 5 has either less than 50 words or more than 600 words. Please keep word limit in between those numbers.', 'danger')
                return render_template("edit.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
                
        for j in range(len(listoftitles)):
            if title.lower() == listoftitles[j].lower():
                flash(u'New Diary Title matches with another diary title you created. Please select a new one.', 'danger')
                return render_template("edit.html", body=body, body2=body2, body3=body3, body4=body4, body5=body5, data=data)
                
        db.execute("UPDATE diaries SET title = ? WHERE diaryid = ?", title, diaryid)
        db.execute("UPDATE diaries SET paragraph1 = ? WHERE diaryid = ?", body, diaryid)
        db.execute("UPDATE diaries SET paragraph2 = ? WHERE diaryid = ?", body2, diaryid)
        db.execute("UPDATE diaries SET paragraph3 = ? WHERE diaryid = ?", body3, diaryid)
        db.execute("UPDATE diaries SET paragraph4 = ? WHERE diaryid = ?", body4, diaryid)
        db.execute("UPDATE diaries SET paragraph5 = ? WHERE diaryid = ?", body5, diaryid)
        
        flash(u'Diary successfully updated!', 'primary')
        return redirect("/mydiaries")
    else:
        diaryid = request.args['id']
        diary = db.execute("SELECT * FROM diaries WHERE diaryid = ?", diaryid)
        data = db.execute("SELECT name FROM users WHERE id = ?", session["user_id"])
        title = diary[0]["title"]
        body = diary[0]["paragraph1"]
        body2 = diary[0]["paragraph2"]
        body3 = diary[0]["paragraph3"]
        body4 = diary[0]["paragraph4"]
        body5 = diary[0]["paragraph5"]
        return render_template("edit.html", title=title, body=body, body2=body2, body3=body3, body4=body4, body5=body5, diaryid=diaryid, data=data)
        
@app.route("/profile")
@loggedin
def profile():
    data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    userid = request.args['id']
    userdata = db.execute("SELECT * FROM users WHERE id = ?", userid)
    return render_template("profile.html", data=data, userdata=userdata)
    
@app.route("/allatonce", methods=["GET", "POST"])
@loggedin
def allatonce():
    if request.method == "POST":
        db.execute("UPDATE diaries SET private = ? WHERE creator_id = ?", 0, session["user_id"])
        flash(u'All diaries successfully privatized!', 'primary')
        return redirect("/settings")
    else:
        db.execute("UPDATE diaries SET private = ? WHERE creator_id = ?", 1, session["user_id"])
        flash(u'All diaries successfully made public!', 'primary')
        return redirect("/settings")

@app.route("/automatic", methods=["POST"])
@loggedin
def automatic():
    if request.method == "POST":
        option = request.form['options']
        current = db.execute("SELECT * from users WHERE id = ?", session["user_id"])
        privacy = current[0]["private"]
        # 0 = private 1 = public
        if option == "public":
            if privacy == 1:
                flash(u'Your diaries are already set to public when being created!', 'warning')
                return redirect("/settings")
            else:
                db.execute("UPDATE users SET private = ? WHERE id = ?", 1, session["user_id"])
                flash(u'Successfully updated settings!', 'primary')
                return redirect("/settings")
        elif option == "private":
            if privacy == 0:
                flash(u'Your diaries are already set to private when being created!', 'warning')
                return redirect("/settings")
            elif privacy == 1:
                db.execute("UPDATE users SET private = ? WHERE id = ?", 0, session["user_id"])
                flash(u'Successfully updated settings!', 'primary')
                return redirect("/settings")
                
@app.route("/viewdiaries")
@loggedin
def viewdiaries():
    userid = request.args['id']
    data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    viewer = data[0]["id"]
    userdata = db.execute("SELECT * FROM users WHERE id = ?", userid)
    userdiaries = db.execute("SELECT * FROM diaries WHERE creator_id = ?", userid)
    print(viewer)
    print(userid)
    if int(viewer) == int(userid):
        return redirect("/mydiaries")
    else:
        return render_template("viewdiaries.html", data=data, userdata=userdata, userdiaries=userdiaries)
    
@app.route("/search", methods=["GET", "POST"])
@loggedin
def search():
    if request.method == "POST":
        data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
        names = request.form.get("search")
        listofnames = db.execute("SELECT * FROM users WHERE name LIKE ?", names + "%")
        return render_template("search.html", names=names, data=data, listofnames=listofnames)
    else:
        data = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
        return render_template("search.html", data=data)
        
if __name__ == "__main__":
    app.run()
