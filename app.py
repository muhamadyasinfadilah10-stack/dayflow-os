from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from database import init_db, get_db
from datetime import date, datetime, timedelta
from ml.engine import estimate_task, train_models, recommend_schedule
app=Flask(__name__); app.secret_key="replace-this-before-deployment"
init_db()

def rows(sql,args=()):
    db=get_db(); out=db.execute(sql,args).fetchall(); db.close(); return out
def one(sql,args=()):
    db=get_db(); out=db.execute(sql,args).fetchone(); db.close(); return out
def execsql(sql,args=()):
    db=get_db(); cur=db.execute(sql,args); db.commit(); last=cur.lastrowid; db.close(); return last

@app.context_processor
def inject(): return {"today":date.today().isoformat(),"current_year":date.today().year}
@app.route("/")
def dashboard():
    stats={
      "open":one("SELECT COUNT(*) n FROM tasks WHERE status NOT IN ('completed','cancelled')")["n"],
      "done":one("SELECT COUNT(*) n FROM tasks WHERE status='completed'")["n"],
      "projects":one("SELECT COUNT(*) n FROM projects WHERE status='active'")["n"],
      "habits":one("SELECT COUNT(*) n FROM habits")["n"],
      "clients":one("SELECT COUNT(*) n FROM clients")["n"]}
    tasks=rows("""SELECT * FROM tasks WHERE status NOT IN ('completed','cancelled')
      ORDER BY CASE priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
      COALESCE(due_date,'9999-12-31') LIMIT 7""")
    events=rows("SELECT * FROM events WHERE event_date>=? ORDER BY event_date,start_time LIMIT 6",(date.today().isoformat(),))
    habits=rows("""SELECT h.*,(SELECT COUNT(*) FROM habit_logs l WHERE l.habit_id=h.id AND l.log_date=?) done
      FROM habits h LIMIT 5""",(date.today().isoformat(),))
    return render_template("dashboard.html",stats=stats,tasks=tasks,events=events,habits=habits)

@app.route("/tasks",methods=["GET","POST"])
def tasks():
    if request.method=="POST":
      execsql("INSERT INTO tasks(title,description,category,priority,due_date,estimated_minutes,energy,status) VALUES(?,?,?,?,?,?,?,?)",
      (request.form["title"],request.form.get("description",""),request.form.get("category","personal"),
       request.form.get("priority","medium"),request.form.get("due_date") or None,
       int(request.form.get("estimated_minutes") or 60),request.form.get("energy","medium"),"planned"))
      flash("Tugas ditambahkan."); return redirect(url_for("tasks"))
    return render_template("tasks.html",tasks=rows("SELECT * FROM tasks ORDER BY created_at DESC"))
@app.post("/tasks/<int:i>/update")
def task_update(i):
    execsql("UPDATE tasks SET status=?,actual_minutes=COALESCE(?,actual_minutes) WHERE id=?",
      (request.form.get("status","planned"),int(request.form["actual_minutes"]) if request.form.get("actual_minutes") else None,i))
    flash("Tugas diperbarui."); return redirect(url_for("tasks"))
@app.post("/tasks/<int:i>/delete")
def task_delete(i):
    execsql("DELETE FROM tasks WHERE id=?",(i,)); flash("Tugas dihapus."); return redirect(url_for("tasks"))

@app.route("/calendar",methods=["GET","POST"])
def calendar():
    if request.method=="POST":
      execsql("INSERT INTO events(title,event_date,start_time,end_time,event_type,locked,notes) VALUES(?,?,?,?,?,?,?)",
       (request.form["title"],request.form["event_date"],request.form["start_time"],request.form["end_time"],
        request.form.get("event_type","personal"),1 if request.form.get("locked") else 0,request.form.get("notes","")))
      flash("Agenda ditambahkan."); return redirect(url_for("calendar"))
    return render_template("calendar.html",events=rows("SELECT * FROM events ORDER BY event_date,start_time"))
@app.post("/calendar/<int:i>/delete")
def event_delete(i):
    execsql("DELETE FROM events WHERE id=?",(i,)); return redirect(url_for("calendar"))

@app.route("/habits",methods=["GET","POST"])
def habits():
    if request.method=="POST":
      execsql("INSERT INTO habits(name,category,target_per_week,description) VALUES(?,?,?,?)",
       (request.form["name"],request.form.get("category","personal"),int(request.form.get("target_per_week",5)),request.form.get("description","")))
      return redirect(url_for("habits"))
    hs=rows("""SELECT h.*,(SELECT COUNT(*) FROM habit_logs l WHERE l.habit_id=h.id AND l.log_date=?) done_today,
      (SELECT COUNT(*) FROM habit_logs l WHERE l.habit_id=h.id AND l.log_date>=?) week_done
      FROM habits h ORDER BY h.id DESC""",(date.today().isoformat(),(date.today()-timedelta(days=6)).isoformat()))
    return render_template("habits.html",habits=hs)
@app.post("/habits/<int:i>/check")
def habit_check(i):
    d=date.today().isoformat(); found=one("SELECT id FROM habit_logs WHERE habit_id=? AND log_date=?",(i,d))
    if found: execsql("DELETE FROM habit_logs WHERE id=?",(found["id"],))
    else: execsql("INSERT INTO habit_logs(habit_id,log_date,note) VALUES(?,?,?)",(i,d,request.form.get("note","")))
    return redirect(url_for("habits"))

@app.route("/goals",methods=["GET","POST"])
def goals():
    if request.method=="POST":
      execsql("INSERT INTO goals(title,description,target_date,progress,category) VALUES(?,?,?,?,?)",
       (request.form["title"],request.form.get("description",""),request.form.get("target_date") or None,
        int(request.form.get("progress",0)),request.form.get("category","personal")))
      return redirect(url_for("goals"))
    return render_template("goals.html",goals=rows("SELECT * FROM goals ORDER BY target_date"))
@app.post("/goals/<int:i>/progress")
def goal_progress(i):
    execsql("UPDATE goals SET progress=? WHERE id=?",(max(0,min(100,int(request.form["progress"]))),i))
    return redirect(url_for("goals"))

@app.route("/projects",methods=["GET","POST"])
def projects():
    if request.method=="POST":
      execsql("INSERT INTO projects(name,description,category,status,due_date) VALUES(?,?,?,?,?)",
       (request.form["name"],request.form.get("description",""),request.form.get("category","personal"),
        "active",request.form.get("due_date") or None))
      return redirect(url_for("projects"))
    return render_template("projects.html",projects=rows("SELECT * FROM projects ORDER BY created_at DESC"))
@app.post("/projects/<int:i>/status")
def project_status(i):
    execsql("UPDATE projects SET status=? WHERE id=?",(request.form["status"],i)); return redirect(url_for("projects"))

@app.route("/business",methods=["GET","POST"])
def business():
    if request.method=="POST":
      execsql("INSERT INTO clients(name,company,email,phone,status,notes) VALUES(?,?,?,?,?,?)",
       (request.form["name"],request.form.get("company",""),request.form.get("email",""),request.form.get("phone",""),
        request.form.get("status","lead"),request.form.get("notes","")))
      return redirect(url_for("business"))
    clients=rows("SELECT * FROM clients ORDER BY created_at DESC")
    totals=one("SELECT COALESCE(SUM(CASE WHEN kind='income' THEN amount ELSE -amount END),0) balance FROM transactions")
    tx=rows("SELECT * FROM transactions ORDER BY tx_date DESC LIMIT 6")
    return render_template("business.html",clients=clients,balance=totals["balance"],transactions=tx)

@app.route("/finance",methods=["GET","POST"])
def finance():
    if request.method=="POST":
      execsql("INSERT INTO transactions(title,kind,amount,tx_date,category,business_name) VALUES(?,?,?,?,?,?)",
       (request.form["title"],request.form["kind"],float(request.form["amount"]),request.form["tx_date"],
        request.form.get("category","other"),request.form.get("business_name","")))
      return redirect(url_for("finance"))
    tx=rows("SELECT * FROM transactions ORDER BY tx_date DESC")
    totals=one("""SELECT COALESCE(SUM(CASE WHEN kind='income' THEN amount ELSE 0 END),0) income,
      COALESCE(SUM(CASE WHEN kind='expense' THEN amount ELSE 0 END),0) expense FROM transactions""")
    return render_template("finance.html",transactions=tx,totals=totals)

@app.route("/notes",methods=["GET","POST"])
def notes():
    if request.method=="POST":
      execsql("INSERT INTO notes(title,body,tags) VALUES(?,?,?)",(request.form["title"],request.form.get("body",""),request.form.get("tags","")))
      return redirect(url_for("notes"))
    return render_template("notes.html",notes=rows("SELECT * FROM notes ORDER BY updated_at DESC"))
@app.post("/notes/<int:i>/delete")
def note_delete(i):
    execsql("DELETE FROM notes WHERE id=?",(i,)); return redirect(url_for("notes"))

@app.route("/focus",methods=["GET","POST"])
def focus():
    if request.method=="POST":
      execsql("INSERT INTO focus_sessions(label,duration_minutes,completed,session_date) VALUES(?,?,?,?)",
       (request.form.get("label","Deep work"),int(request.form.get("duration_minutes",25)),1,date.today().isoformat()))
      return redirect(url_for("focus"))
    sessions=rows("SELECT * FROM focus_sessions ORDER BY id DESC LIMIT 20")
    total=one("SELECT COALESCE(SUM(duration_minutes),0) n FROM focus_sessions WHERE completed=1")["n"]
    return render_template("focus.html",sessions=sessions,total=total)

@app.route("/analytics")
def analytics():
    weekly=rows("""SELECT date(created_at) day,COUNT(*) created FROM tasks
      WHERE created_at>=datetime('now','-6 days') GROUP BY date(created_at) ORDER BY day""")
    completed=one("SELECT COUNT(*) n FROM tasks WHERE status='completed'")["n"]
    total=one("SELECT COUNT(*) n FROM tasks")["n"]
    habit_count=one("SELECT COUNT(*) n FROM habit_logs WHERE log_date>=?",((date.today()-timedelta(days=6)).isoformat(),))["n"]
    return render_template("analytics.html",weekly=weekly,completed=completed,total=total,habit_count=habit_count)

@app.route("/assistant")
def assistant(): return render_template("assistant.html")
@app.post("/api/ai/estimate")
def ai_estimate():
    p=request.get_json(force=True); result=estimate_task(p.get("category","personal"),p.get("priority","medium"),int(p.get("complexity",3)))
    return jsonify(result)
@app.post("/api/ai/schedule")
def ai_schedule():
    pending=rows("SELECT * FROM tasks WHERE status NOT IN ('completed','cancelled') ORDER BY due_date")
    events=rows("SELECT * FROM events WHERE event_date=? ORDER BY start_time",(date.today().isoformat(),))
    return jsonify(recommend_schedule([dict(x) for x in pending],[dict(x) for x in events]))
@app.post("/api/ml/train")
def ml_train(): return jsonify(train_models())

@app.route("/settings")
def settings(): return render_template("settings.html")
if __name__=="__main__": app.run(debug=True)
