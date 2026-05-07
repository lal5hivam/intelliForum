from flask import Blueprint, render_template


web_bp = Blueprint("web", __name__)


@web_bp.get("/")
def home():
    return render_template("home.html")


@web_bp.get("/login")
def login_page():
    return render_template("login.html")


@web_bp.get("/register")
def register_page():
    return render_template("register.html")


@web_bp.get("/questions/new")
def create_question_page():
    return render_template("create_question.html")


@web_bp.get("/questions/<question_id>")
def question_page(question_id):
    return render_template("question_detail.html", question_id=question_id)


@web_bp.get("/subs/new")
def create_sub_page():
    return render_template("create_sub.html")


@web_bp.get("/subs/<slug>")
def sub_page(slug):
    return render_template("sub_detail.html", slug=slug)


@web_bp.get("/search")
def search_page():
    return render_template("search.html")


@web_bp.get("/users/<user_id>")
def profile_page(user_id):
    return render_template("profile.html", user_id=user_id)


@web_bp.get("/admin")
def admin_page():
    return render_template("admin.html")
