import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)


def read_db_password() -> str | None:
    pw_file = os.getenv("DB_PASSWORD_FILE")
    if pw_file and os.path.exists(pw_file):
        with open(pw_file) as f:
            return f.read().strip() or None
    # fallback для локального dev без секрета
    return os.getenv("DB_PASSWORD")


# Пытаемся собрать настройки Postgres
db_user = os.getenv("DB_USER")
db_name = os.getenv("DB_NAME")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_password = read_db_password()

if db_user and db_name and db_host and db_port and db_password:
    # Есть все параметры для Postgres — используем его
    default_db_uri = (
        f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    )
else:
    # Чего‑то не хватает — уходим в локальный SQLite
    default_db_uri = "sqlite:///tasks.db"

# Можно явно переопределить через DATABASE_URL, иначе используем default_db_uri
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", default_db_uri)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))


with app.app_context():
    db.create_all()


@app.route("/")
def index():
    tasks = Task.query.all()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if title:
            db.session.add(Task(title=title, description=description))
            db.session.commit()
        return redirect(url_for("index"))
    return render_template("add_task.html")


@app.route("/delete/<int:id>")
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/healthcheck")
def healthcheck():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=os.getenv("FLASK_ENV") == "development")
