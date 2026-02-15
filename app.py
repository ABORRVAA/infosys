from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
import mysql.connector

# ✅ CREATE FLASK APP
app = Flask(__name__)

CORS(app)
bcrypt = Bcrypt(app)

# 🔐 LONG SECRET KEY (Removes warning)
app.config["JWT_SECRET_KEY"] = "SUPER_SECRET_KEY_2026_SITE_SURVEY_PROJECT_123456789_ABC"

jwt = JWTManager(app)

# ✅ MYSQL CONNECTION
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Apsara@13ams", 
    database="site_survey"
)

# ---------------------------------------------------
#                  PAGE ROUTES
# ---------------------------------------------------

@app.route('/')
def home():
    return render_template("login.html")


@app.route('/login_page')
def login_page():
    return render_template("login.html")


@app.route('/register_page')
def register_page():
    return render_template("register.html")


@app.route('/dashboard_page')
def dashboard_page():
    return render_template("dashboard.html")


# ---------------------------------------------------
#                  REGISTER API
# ---------------------------------------------------

@app.route('/register', methods=['POST'])
def register():

    data = request.get_json()

    username = data.get('username')
    password = data.get('password')

    cursor = conn.cursor()

    # ✅ Check if user exists
    cursor.execute(
        "SELECT * FROM users WHERE username=%s",
        (username,)
    )

    if cursor.fetchone():
        return jsonify({"msg": "User already exists"}), 400

    # ✅ Hash password
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    cursor.execute(
        "INSERT INTO users (username, password) VALUES (%s,%s)",
        (username, hashed_password)
    )

    conn.commit()

    return jsonify({"msg": "User created successfully"}), 201


# ---------------------------------------------------
#                  LOGIN API
# ---------------------------------------------------

@app.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    username = data.get('username')
    password = data.get('password')

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE username=%s",
        (username,)
    )

    user = cursor.fetchone()

    if not user:
        return jsonify({"msg": "Invalid username"}), 401

    if not bcrypt.check_password_hash(user['password'], password):
        return jsonify({"msg": "Invalid password"}), 401

    # ✅ CREATE JWT TOKEN
    access_token = create_access_token(identity=user['id'])

    return jsonify(
        access_token=access_token,
        username=username
    )


# ---------------------------------------------------
#             PROTECTED DASHBOARD API
# ---------------------------------------------------

@app.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():

    current_user = get_jwt_identity()

    return jsonify({
        "message": f"Welcome User ID {current_user} 🎉"
    })


# ---------------------------------------------------
#                CREATE SITE API
# ---------------------------------------------------

@app.route('/create_site', methods=['POST'])
@jwt_required()
def create_site():

    data = request.get_json()
    current_user = get_jwt_identity()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sites
        (site_name, location, site_type, floors,
        power_available, cooling, accessibility, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        data.get('site_name'),
        data.get('location'),
        data.get('site_type'),
        data.get('floors'),
        data.get('power_available'),
        data.get('cooling'),
        data.get('accessibility'),
        current_user
    ))

    conn.commit()

    return jsonify({"msg": "Site created successfully"})


# ---------------------------------------------------
#                VIEW MY SITES (VERY IMPORTANT)
# ---------------------------------------------------

@app.route('/my_sites', methods=['GET'])
@jwt_required()
def my_sites():

    current_user = get_jwt_identity()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM sites WHERE created_by=%s",
        (current_user,)
    )

    sites = cursor.fetchall()

    return jsonify(sites)


# ---------------------------------------------------
#                  RUN SERVER
# ---------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)