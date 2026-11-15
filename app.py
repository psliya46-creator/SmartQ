
from flask import Flask, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, create_tables
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify

app = Flask(__name__)
app.secret_key = "smartq-development-key"

create_tables()

@app.route('/')
def home():
    return render_template('index.html')




@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    conn = get_db_connection()

    user = conn.execute(
        "SELECT name FROM users WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()

    token = conn.execute(
    """SELECT token_id, status, readiness FROM tokens
       WHERE user_id = ? AND status = 'WAITING'
       ORDER BY token_id DESC LIMIT 1""",
    (session['user_id'],)
).fetchone()

    queue_position = None
    estimated_wait = None
    assigned_counter = None

    if token:
        position = conn.execute(
            """SELECT COUNT(*) AS position
               FROM tokens
               WHERE status = 'WAITING'
               AND token_id <= ?""",
            (token['token_id'],)
        ).fetchone()

        queue_position = position['position']
        estimated_wait = queue_position * 5
        if queue_position % 2 == 1:
            assigned_counter = "Counter 1"

        else:
            assigned_counter = "Counter 2"

    conn.close()

    if user is None:
        session.clear()
        return redirect(url_for('login'))

    return render_template(
    'dashboard.html',
    name=user['name'],
    token=token,
    queue_position=queue_position,
    estimated_wait=estimated_wait,
    assigned_counter=assigned_counter
)
@app.route('/products')
def products():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    return render_template('products.html')



@app.route('/navigation')
def navigation():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    selected_product = request.args.get('product', '').strip()

    product_locations = {
        "Milk": {"aisle": "Aisle 1", "shelf": "Shelf 2"},
        "Rice": {"aisle": "Aisle 2", "shelf": "Shelf 1"},
        "Bread": {"aisle": "Aisle 3", "shelf": "Shelf 2"},
        "Sugar": {"aisle": "Aisle 2", "shelf": "Shelf 3"},
        "Biscuits": {"aisle": "Aisle 4", "shelf": "Shelf 1"},
        "Cooking Oil": {"aisle": "Aisle 5", "shelf": "Shelf 2"}
    }

    destination = product_locations.get(selected_product)

    route_text = None

    if destination:
        route_text = (
            f"Entrance → {destination['aisle']} "
            f"→ {destination['shelf']} → {selected_product}"
        )

    return render_template(
        'navigation.html',
        selected_product=selected_product,
        destination=destination,
        route_text=route_text
    )

@app.route('/api/navigation')
def api_navigation():

    if 'user_id' not in session:
        return jsonify({"error": "Please log in first"}), 401

    selected_product = request.args.get('product', '').strip()

    product_locations = {
        "Milk": {"aisle": "Aisle 1", "shelf": "Shelf 2"},
        "Rice": {"aisle": "Aisle 2", "shelf": "Shelf 1"},
        "Bread": {"aisle": "Aisle 3", "shelf": "Shelf 2"},
        "Sugar": {"aisle": "Aisle 2", "shelf": "Shelf 3"},
        "Biscuits": {"aisle": "Aisle 4", "shelf": "Shelf 1"},
        "Cooking Oil": {"aisle": "Aisle 5", "shelf": "Shelf 2"}
    }

    destination = product_locations.get(selected_product)

    if not destination:
        return jsonify({"error": "Product not found"}), 404

    return jsonify({
        "product": selected_product,
        "aisle": destination["aisle"],
        "shelf": destination["shelf"],
        "source": "Entrance"
    })



@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for('register'))

        password_hash = generate_password_hash(password)

        conn = get_db_connection()

        try:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash)
            )
            conn.commit()
            flash("Registration successful! Please log in.")
            return redirect(url_for('login'))

        except Exception:
            flash("This email may already be registered. Please try another.")

        finally:
            conn.close()

    return render_template('register.html')




@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            flash("Login successful!")
            return redirect(url_for('dashboard'))

        flash("Invalid email or password.")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.")
    return redirect(url_for('login'))


@app.route('/join_queue', methods=['POST'])
def join_queue():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    existing_token = conn.execute(
        """SELECT token_id FROM tokens
           WHERE user_id = ? AND status = 'WAITING'""",
        (session['user_id'],)
    ).fetchone()

    if existing_token:
        flash("You have already joined the queue!")
    else:
        conn.execute(
            "INSERT INTO tokens (user_id) VALUES (?)",
            (session['user_id'],)
        )
        conn.commit()
        flash("You have successfully joined the queue!")

    conn.close()
    return redirect(url_for('dashboard'))



@app.route('/not_ready', methods=['POST'])
def not_ready():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    conn.execute(
        """UPDATE tokens
           SET readiness = 'NOT_READY'
           WHERE user_id = ? AND status = 'WAITING'""",
        (session['user_id'],)
    )

    conn.commit()
    conn.close()

    flash("Your status is now Not Ready Yet.")
    return redirect(url_for('dashboard'))


@app.route('/ready', methods=['POST'])
def ready():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    conn.execute(
        """UPDATE tokens
           SET readiness = 'READY'
           WHERE user_id = ? AND status = 'WAITING'""",
        (session['user_id'],)
    )

    conn.commit()
    conn.close()

    flash("You are ready for billing!")
    return redirect(url_for('dashboard'))


if __name__ == '__main__':
    app.run(debug=True)
