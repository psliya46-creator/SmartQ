
from flask import Flask, render_template, request, redirect, url_for, flash, session,jsonify
import os
from database import get_db_connection, create_tables, create_initial_staff
from smartq_engine import calculate_queue_metrics
from linked_queue import LinkedQueue
import time
from werkzeug.security import generate_password_hash, check_password_hash
from scheduling.cpu_scheduling import schedule_from_smartq
from member3_modules.counter_manager import fcfs, sjf, round_robin
from navigation.products import (
    search_product,
    products as product_catalogue
)
from navigation.dijkstra import dijkstra_with_distance
from navigation.map import supermarket_map
import navigation.map as map_module

app = Flask(__name__)
app.secret_key = os.environ["SMARTQ_SECRET_KEY"]

create_tables()
create_initial_staff()
print("MAP FILE:", map_module.__file__)
print("MAP COUNT:", len(supermarket_map))
print("MAP NODES:", list(supermarket_map.keys()))

# Initialize Member 2's linked-list queue
linked_queue = LinkedQueue()


def sync_linked_queue(conn):
    """
    Rebuild the linked-list queue using active,
    ready customers from SQLite.
    """

    rows = conn.execute("""
        SELECT token_id
        FROM tokens
        WHERE status = 'WAITING'
          AND readiness = 'READY'
        ORDER BY joined_at ASC, token_id ASC
    """).fetchall()

    token_ids = [row['token_id'] for row in rows]

    linked_queue.rebuild(token_ids)


# Rebuild the linked-list queue when SmartQ starts
startup_conn = get_db_connection()

try:
    sync_linked_queue(startup_conn)
finally:
    startup_conn.close()

def get_queue_metrics(conn):
    """
    Read the complete queue snapshot and calculate metrics
    using the stateless C engine.

    This function does not modify the database.
    """

    rows = conn.execute("""
        SELECT token_id, user_id, status, readiness,
               counter, priority, joined_at, ready_at
        FROM tokens
        ORDER BY token_id
    """).fetchall()

    results = calculate_queue_metrics(
        rows,
        now_epoch=int(time.time())
    )

    return {
        result["token_id"]: result
        for result in results
    }

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/start_checkout/<int:token_id>', methods=['POST'])
def start_checkout(token_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'staff':
            conn.rollback()
            flash("Staff access only!")
            return redirect(url_for('dashboard'))

        token = conn.execute("""
            SELECT token_id, counter
            FROM tokens
            WHERE token_id = ?
              AND status = 'WAITING'
              AND readiness = 'READY'
              AND counter IN (1, 2)
        """, (token_id,)).fetchone()

        if not token:
            conn.rollback()
            flash("Token not found, not ready, or not assigned.")
            return redirect(url_for('staff_dashboard'))

        serving = conn.execute("""
            SELECT token_id
            FROM tokens
            WHERE counter = ?
              AND status = 'SERVING'
            LIMIT 1
        """, (token['counter'],)).fetchone()

        if serving:
            conn.rollback()
            flash(
                f"Counter {token['counter']} already has "
                f"a customer being served."
            )
            return redirect(url_for('staff_dashboard'))

        metrics = get_queue_metrics(conn)
        token_metrics = metrics.get(token_id)

        if not token_metrics or token_metrics['queue_position'] != 1:
            conn.rollback()
            flash("Please serve the first customer in this counter's queue.")
            return redirect(url_for('staff_dashboard'))

        updated = conn.execute("""
            UPDATE tokens
            SET status = 'SERVING'
            WHERE token_id = ?
              AND status = 'WAITING'
              AND readiness = 'READY'
        """, (token_id,))

        if updated.rowcount != 1:
            conn.rollback()
            flash("Unable to start checkout. Please refresh the queue.")
            return redirect(url_for('staff_dashboard'))

        conn.commit()

        sync_linked_queue(conn)

        flash(f"Checkout started for Token #{token_id}.")

    except Exception:
        conn.rollback()
        app.logger.exception("Error starting checkout")
        flash("An error occurred while starting checkout.")

    finally:
        conn.close()

    return redirect(url_for('staff_dashboard'))
@app.route('/complete_checkout/<int:token_id>', methods=['POST'])
def complete_checkout(token_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'staff':
            conn.rollback()
            flash("Staff access only!")
            return redirect(url_for('dashboard'))

        token = conn.execute("""
            SELECT token_id
            FROM tokens
            WHERE token_id = ?
              AND status = 'SERVING'
        """, (token_id,)).fetchone()

        if not token:
            conn.rollback()
            flash("Token is not currently being served.")
            return redirect(url_for('staff_dashboard'))

        conn.execute("""
            UPDATE tokens
            SET status = 'COMPLETED'
            WHERE token_id = ?
              AND status = 'SERVING'
        """, (token_id,))

        conn.commit()

        sync_linked_queue(conn)

        flash(f"Token #{token_id} checkout completed!")

    except Exception:
        conn.rollback()
        app.logger.exception("Error completing checkout")
        flash("An error occurred while completing checkout.")

    finally:
        conn.close()

    return redirect(url_for('staff_dashboard'))
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        user = conn.execute(
            "SELECT name FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user:
            flash("User account not found.")
            return redirect(url_for('login'))

        token = conn.execute(
            """
            SELECT token_id, status, readiness, counter
            FROM tokens
            WHERE user_id = ?
            ORDER BY token_id DESC
            LIMIT 1
            """,
            (session['user_id'],)
        ).fetchone()

        queue_position = None
        estimated_wait = None
        assigned_counter = None

        if token and token['status'] == 'WAITING':

            if token['counter'] == 1:
                assigned_counter = "Counter 1"
            elif token['counter'] == 2:
                assigned_counter = "Counter 2"
            else:
                assigned_counter = "Not Assigned"

            metrics = get_queue_metrics(conn)
            result = metrics.get(token['token_id'])

            if result and token['readiness'] == 'READY':
                queue_position = result['queue_position']
                estimated_wait = int(
                    result['estimated_wait_time'] / 60
                )

        return render_template(
            'dashboard.html',
            name=user['name'],
            token=token,
            queue_position=queue_position,
            estimated_wait=estimated_wait,
            assigned_counter=assigned_counter
        )

    except Exception:
        app.logger.exception("Error loading customer dashboard")
        flash("Unable to load your dashboard.")
        return redirect(url_for('login'))

    finally:
        conn.close()


@app.route('/api/queue_status')
def queue_status():

    if 'user_id' not in session:
        return jsonify({"error": "Please log in first"}), 401

    conn = get_db_connection()

    try:
        token = conn.execute(
            """
            SELECT token_id, status, readiness, counter
            FROM tokens
            WHERE user_id = ?
            ORDER BY token_id DESC
            LIMIT 1
            """,
            (session['user_id'],)
        ).fetchone()

        if not token:
            return jsonify({
                "message": "No queue token",
                "feedback_exists": False
            })

        queue_position = None
        estimated_wait = None

        if token['status'] == 'WAITING' and token['readiness'] == 'READY':

            metrics = get_queue_metrics(conn)
            result = metrics.get(token['token_id'])

            if result:
                queue_position = result['queue_position']
                estimated_wait = int(
                    result['estimated_wait_time'] / 60
                )

        feedback = conn.execute(
            """
            SELECT 1 FROM feedback
            WHERE token_id = ? AND user_id = ?
            """,
            (token['token_id'], session['user_id'])
        ).fetchone()

        return jsonify({
            "token_id": token['token_id'],
            "status": token['status'],
            "readiness": token['readiness'],
            "counter": token['counter'],
            "queue_position": queue_position,
            "estimated_wait": estimated_wait,
            "feedback_exists": feedback is not None
        })

    except Exception:
        app.logger.exception("Error loading customer queue status")
        return jsonify({
            "error": "Unable to load queue status"
        }), 500

    finally:
        conn.close()
@app.route('/products')
def products():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    return render_template(
    'products.html',
    product_catalogue=list(product_catalogue.values())
)

@app.route('/navigation/checkpoints')
def navigation_checkpoints():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    print("TOTAL CHECKPOINTS:", len(supermarket_map))

    return render_template(
        'checkpoint_qr.html',
        checkpoint_ids=list(supermarket_map.keys())
    )

@app.route('/navigation')
def navigation():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    selected_product = request.args.get('product', '').strip()
    product = search_product(selected_product)

    destination = None
    route = []
    route_text = None
    route_distance = None

    if product:
        aisle_number = product['aisle']
        section = product['section']
        shelf_destination = product['destination']

        try:
            route, route_distance = dijkstra_with_distance(
                'entrance',
                shelf_destination
            )
        except ValueError:
            flash("No walking route found for this product.")
            return redirect(url_for('products'))

        destination = {
            "aisle": str(aisle_number).replace("Aisle ", "").replace("aisle ", ""),
            "shelf": f"Section {section}",
            "shelf_name": shelf_destination,
            "product": product['name']
        }


    route_labels = []

    for node in route:
        if node == "entrance":
            route_labels.append("Entrance")

        elif node == "checkout":
            route_labels.append("Checkout")

        elif node.startswith("front_cross_"):
            number = node.replace("front_cross_", "")
            route_labels.append(f"Front Cross-Corridor {number}")

        elif node.startswith("middle_cross_"):
            number = node.replace("middle_cross_", "")
            route_labels.append(f"Middle Cross-Corridor {number}")

        elif node.startswith("rear_cross_"):
            number = node.replace("rear_cross_", "")
            route_labels.append(f"Rear Cross-Corridor {number}")

        elif node.endswith("_front"):
            aisle = node.replace("aisle", "").replace("_front", "")
            route_labels.append(f"Aisle {aisle} Front")

        elif node.endswith("_rear"):
            aisle = node.replace("aisle", "").replace("_rear", "")
            route_labels.append(f"Aisle {aisle} Rear")

        elif node.startswith("aisle"):
            aisle = node.replace("aisle", "")
            route_labels.append(f"Aisle {aisle}")

        elif node.endswith("_shelf"):
            route_labels.append(
                f"{section} - {product['name']} Shelf"
            )

    route_text = " → ".join(route_labels)

    return render_template(
        'navigation.html',
        selected_product=selected_product,
        product=product,
        destination=destination,
        route_text=route_text,
        bfs_route=route,
        route_distance=route_distance,
        start_location="entrance"
    )


@app.route('/checkout')
def checkout():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    conn = get_db_connection()

    counter1_count = conn.execute("""
        SELECT COUNT(*) AS total
        FROM tokens
        WHERE status = 'WAITING'
        AND readiness = 'READY'
        AND counter = 1
    """).fetchone()['total']

    counter2_count = conn.execute("""
        SELECT COUNT(*) AS total
        FROM tokens
        WHERE status = 'WAITING'
        AND readiness = 'READY'
        AND counter = 2
    """).fetchone()['total']

    conn.close()

    counter1_status = "Busy" if counter1_count > 0 else "Available"
    counter2_status = "Busy" if counter2_count > 0 else "Available"

    if counter1_count <= counter2_count:
        recommended_counter = "Counter 1"
    else:
        recommended_counter = "Counter 2"

    return render_template(
        'checkout.html',
        counter1_count=counter1_count,
        counter2_count=counter2_count,
        counter1_status=counter1_status,
        counter2_status=counter2_status,
        recommended_counter=recommended_counter
    )



@app.route('/api/navigation')
def api_navigation():
    if 'user_id' not in session:
        return jsonify({"error": "Please log in first"}), 401

    selected_product = request.args.get('product', '').strip()
    product = search_product(selected_product)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    aisle_number = product['aisle']
    section = product['section']
    shelf_destination = product['destination']

    try:
        route, route_distance = dijkstra_with_distance(
            'entrance',
            shelf_destination
        )
    except ValueError:
        return jsonify({"error": "Route not found"}), 400

    route_labels = []

    for node in route:
        if node == "entrance":
            route_labels.append("Entrance")

        elif node == "checkout":
            route_labels.append("Checkout")

        elif node.startswith("front_cross_"):
            number = node.replace("front_cross_", "")
            route_labels.append(f"Front Cross-Corridor {number}")

        elif node.startswith("middle_cross_"):
            number = node.replace("middle_cross_", "")
            route_labels.append(f"Middle Cross-Corridor {number}")

        elif node.startswith("rear_cross_"):
            number = node.replace("rear_cross_", "")
            route_labels.append(f"Rear Cross-Corridor {number}")

        elif node.endswith("_front"):
            aisle = node.replace("aisle", "").replace("_front", "")
            route_labels.append(f"Aisle {aisle} Front")

        elif node.endswith("_rear"):
            aisle = node.replace("aisle", "").replace("_rear", "")
            route_labels.append(f"Aisle {aisle} Rear")

        elif node.startswith("aisle"):
            aisle = node.replace("aisle", "")
            route_labels.append(f"Aisle {aisle}")

        elif node.endswith("_shelf"):
            route_labels.append(
                f"{section} - {product['name']} Shelf"
            )

    return jsonify({
        "product": product['name'],
        "category": product['category'],
        "aisle": f"Aisle {aisle_number}",
        "section": section,
        "source": "Entrance",
        "destination": shelf_destination,
        "route": route,
        "route_labels": route_labels,
        "route_text": " → ".join(route_labels),
        "route_distance": round(route_distance, 2),
        "distance_unit": "metres",
        "algorithm": "Dijkstra"
    })


@app.route('/api/qr_checkpoint', methods=['POST'])
def api_qr_checkpoint():
    if 'user_id' not in session:
        return jsonify({"error": "Please log in first"}), 401

    data = request.get_json(silent=True) or {}

    checkpoint = str(data.get('checkpoint', '')).strip()
    selected_product = str(data.get('product', '')).strip()

    if checkpoint not in supermarket_map:
        return jsonify({"error": "Invalid QR checkpoint"}), 400

    product = search_product(selected_product)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    destination = product['destination']

    try:
        route, route_distance = dijkstra_with_distance(
            checkpoint,
            destination
        )
    except ValueError:
        return jsonify({
            "error": "No route found from this checkpoint"
        }), 400

    route_labels = []

    for node in route:
        if node == "entrance":
            route_labels.append("Entrance")

        elif node == "checkout":
            route_labels.append("Checkout")

        elif node.startswith("front_cross_"):
            number = node.replace("front_cross_", "")
            route_labels.append(f"Front Cross-Corridor {number}")

        elif node.startswith("middle_cross_"):
            number = node.replace("middle_cross_", "")
            route_labels.append(f"Middle Cross-Corridor {number}")

        elif node.startswith("rear_cross_"):
            number = node.replace("rear_cross_", "")
            route_labels.append(f"Rear Cross-Corridor {number}")

        elif node.endswith("_front"):
            aisle = node.replace("aisle", "").replace("_front", "")
            route_labels.append(f"Aisle {aisle} Front")

        elif node.endswith("_rear"):
            aisle = node.replace("aisle", "").replace("_rear", "")
            route_labels.append(f"Aisle {aisle} Rear")

        elif node.startswith("aisle"):
            aisle = node.replace("aisle", "")
            route_labels.append(f"Aisle {aisle}")

        elif node.endswith("_shelf"):
            route_labels.append(
                f"{product['section']} - {product['name']} Shelf"
            )

    return jsonify({
        "success": True,
        "current_position": checkpoint,
        "current_position_label": (
            "Aisle " + checkpoint.replace("aisle", "")
            if checkpoint.startswith("aisle")
            else checkpoint.replace("_", " ").title()
        ),
        "product": product['name'],
        "destination": destination,
        "route": route,
        "route_labels": route_labels,
        "route_text": " → ".join(route_labels),
        "route_distance": round(route_distance, 2),
        "distance_unit": "metres",
        "algorithm": "Dijkstra"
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

        try:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            flash("Login successful!")

            if user['role'] == 'staff':
                return redirect(url_for('staff_dashboard'))
            else:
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

    try:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'customer':
            conn.rollback()
            flash("Only customer accounts can join the queue!")
            return redirect(url_for('dashboard'))

        existing_token = conn.execute("""
            SELECT token_id FROM tokens
            WHERE user_id = ?
              AND status IN ('WAITING', 'SERVING')
        """, (session['user_id'],)).fetchone()

        if existing_token:
            conn.rollback()
            flash("You have already joined the queue!")
            return redirect(url_for('dashboard'))

        now = int(time.time())

        cursor = conn.execute("""
            INSERT INTO tokens (
                user_id, status, readiness, counter,
                priority, joined_at, ready_at
            )
            VALUES (?, 'WAITING', 'READY', 0, 5, ?, ?)
        """, (session['user_id'], now, now))

        new_token_id = cursor.lastrowid

        metrics = get_queue_metrics(conn)
        result = metrics.get(new_token_id)

        if not result:
            raise RuntimeError("C engine did not return the new token.")

        recommended_counter = result['recommended_counter']

        if recommended_counter not in (1, 2):
            raise RuntimeError("C engine returned an invalid counter.")

        conn.execute("""
            UPDATE tokens
            SET counter = ?
            WHERE token_id = ?
              AND status = 'WAITING'
              AND readiness = 'READY'
        """, (recommended_counter, new_token_id))

        conn.commit()

        sync_linked_queue(conn)

        flash(f"You have joined Counter {recommended_counter}'s queue!")

    except Exception:
        conn.rollback()
        app.logger.exception("Error joining queue")
        flash("Unable to join the queue. Please try again.")

    finally:
        conn.close()

    return redirect(url_for('dashboard'))
@app.route('/not_ready', methods=['POST'])
def not_ready():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        conn.execute("""
            UPDATE tokens
            SET readiness = 'NOT_READY'
            WHERE user_id = ?
              AND status = 'WAITING'
        """, (session['user_id'],))

        conn.commit()

        sync_linked_queue(conn)

        flash("Your status is now Not Ready Yet.")

    except Exception:
        conn.rollback()
        app.logger.exception("Error updating readiness")
        flash("Unable to update your readiness status.")

    finally:
        conn.close()

    return redirect(url_for('dashboard'))
@app.route('/ready', methods=['POST'])
def ready():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        now = int(time.time())

        conn.execute("""
            UPDATE tokens
            SET readiness = 'READY',
                ready_at = ?
            WHERE user_id = ?
              AND status = 'WAITING'
              AND readiness = 'NOT_READY'
        """, (now, session['user_id']))

        metrics = get_queue_metrics(conn)

        for token_id, result in metrics.items():

            if result['recommended_counter'] in (1, 2):

                conn.execute("""
                    UPDATE tokens
                    SET counter = ?
                    WHERE token_id = ?
                      AND status = 'WAITING'
                      AND readiness = 'READY'
                      AND (counter IS NULL OR counter = 0)
                """, (result['recommended_counter'], token_id))

        conn.commit()

        sync_linked_queue(conn)

        flash("You are ready for billing!")

    except Exception:
        conn.rollback()
        app.logger.exception("Error updating readiness")
        flash("Unable to update your readiness status.")

    finally:
        conn.close()

    return redirect(url_for('dashboard'))

@app.route('/cancel_queue', methods=['POST'])
def cancel_queue():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        result = conn.execute("""
            UPDATE tokens
            SET status = 'CANCELLED'
            WHERE user_id = ?
              AND status = 'WAITING'
        """, (session['user_id'],))

        conn.commit()

        sync_linked_queue(conn)

        if result.rowcount > 0:
            flash("Your queue token has been cancelled successfully.")
        else:
            flash("You do not have an active queue token to cancel.")

    except Exception:
        conn.rollback()
        app.logger.exception("Error cancelling queue")
        flash("Unable to cancel your queue token.")

    finally:
        conn.close()

    return redirect(url_for('dashboard'))
@app.route('/staff')
def staff_dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'staff':
            flash("Staff access only!")
            return redirect(url_for('dashboard'))

        metrics = get_queue_metrics(conn)

        counter1_tokens = conn.execute("""
            SELECT tokens.token_id, tokens.readiness,
                   tokens.status, tokens.counter, users.name
            FROM tokens
            JOIN users ON tokens.user_id = users.user_id
            WHERE tokens.status IN ('WAITING', 'SERVING')
              AND tokens.counter = 1
            ORDER BY
                CASE WHEN tokens.status = 'SERVING' THEN 0
                     WHEN tokens.readiness = 'READY' THEN 1
                     ELSE 2 END,
                tokens.token_id ASC
        """).fetchall()

        
        counter2_tokens = conn.execute("""
            SELECT tokens.token_id, tokens.readiness,
                   tokens.status, tokens.counter, users.name
            FROM tokens
            JOIN users ON tokens.user_id = users.user_id
            WHERE tokens.status IN ('WAITING', 'SERVING')
              AND tokens.counter = 2
            ORDER BY
                CASE WHEN tokens.status = 'SERVING' THEN 0
                     WHEN tokens.readiness = 'READY' THEN 1
                     ELSE 2 END,
                tokens.token_id ASC
        """).fetchall()

        def prepare_tokens(rows):
            prepared = []

            for row in rows:
                token = dict(row)
                result = metrics.get(token['token_id'], {})

                token['queue_position'] = result.get(
                    'queue_position', 0
                )

                wait_seconds = result.get(
                    'estimated_wait_time', 0
                )

                token['estimated_wait_minutes'] = int(
                    wait_seconds / 60
                )

                prepared.append(token)

            return prepared

        counter1_tokens = prepare_tokens(counter1_tokens)
        counter2_tokens = prepare_tokens(counter2_tokens)

        # Fetch customer product requests
        product_requests = conn.execute("""
            SELECT
                pr.request_id,
                pr.product_name,
                pr.description,
                pr.status,
                pr.created_at,
                u.name AS customer_name
            FROM product_requests pr
            JOIN users u ON pr.user_id = u.user_id
            ORDER BY
                CASE WHEN pr.status = 'PENDING' THEN 0 ELSE 1 END,
                pr.created_at DESC
        """).fetchall()

        return render_template(
            'staff.html',
            counter1_tokens=counter1_tokens,
            counter2_tokens=counter2_tokens,
            product_requests=product_requests
        )

    except Exception:
        app.logger.exception("Error loading staff dashboard")
        flash("Unable to load the staff dashboard.")
        return redirect(url_for('dashboard'))

    finally:
        conn.close()




@app.route('/staff_feedback')
def staff_feedback():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    user = conn.execute(
        "SELECT role FROM users WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()

    if not user or user['role'] != 'staff':
        conn.close()
        flash("Staff access only!")
        return redirect(url_for('dashboard'))

    feedback_list = conn.execute("""
        SELECT feedback.feedback_id,
               feedback.token_id,
               feedback.rating,
               feedback.comment,
               feedback.created_at,
               users.name
        FROM feedback
        JOIN users ON feedback.user_id = users.user_id
        ORDER BY feedback.created_at DESC
    """).fetchall()

    total_feedback = len(feedback_list)

    average_rating = conn.execute("""
        SELECT ROUND(AVG(rating), 1)
        FROM feedback
    """).fetchone()[0] or 0

    rating_counts = conn.execute("""
        SELECT rating, COUNT(*) AS total
        FROM feedback
        GROUP BY rating
    """).fetchall()

    rating_summary = {i: 0 for i in range(1, 6)}

    for row in rating_counts:
        rating_summary[row['rating']] = row['total']

    conn.close()

    return render_template(
        'staff_feedback.html',
        feedback_list=feedback_list,
        total_feedback=total_feedback,
        average_rating=average_rating,
        rating_summary=rating_summary
    )




@app.route('/api/staff_queue_status')
def staff_queue_status():

    if 'user_id' not in session:
        return jsonify({"error": "Please log in first"}), 401

    conn = get_db_connection()

    try:
        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'staff':
            return jsonify({"error": "Staff access only"}), 403

        metrics = get_queue_metrics(conn)

        rows = conn.execute("""
            SELECT tokens.token_id, tokens.readiness,
                   tokens.status, tokens.counter, users.name
            FROM tokens
            JOIN users ON tokens.user_id = users.user_id
            WHERE tokens.status IN ('WAITING', 'SERVING')
              AND tokens.counter IN (1, 2)
        """).fetchall()

        counter1_tokens = []
        counter2_tokens = []

        for row in rows:
            token = dict(row)
            result = metrics.get(token['token_id'], {})

            token['queue_position'] = result.get(
                'queue_position', 0
            )

            wait_seconds = result.get(
                'estimated_wait_time', 0
            )

            token['estimated_wait_minutes'] = int(
                wait_seconds / 60
            )

            if token['counter'] == 1:
                counter1_tokens.append(token)
            elif token['counter'] == 2:
                counter2_tokens.append(token)

        def sort_tokens(tokens):
            tokens.sort(
                key=lambda token: (
                    0 if token['status'] == 'SERVING' else
                    1 if token['readiness'] == 'READY' else 2,
                    token['queue_position']
                    if token['queue_position'] > 0
                    else float('inf'),
                    token['token_id']
                )
            )

        sort_tokens(counter1_tokens)
        sort_tokens(counter2_tokens)

        return jsonify({
            "counter1": counter1_tokens,
            "counter2": counter2_tokens
        })

    except Exception:
        app.logger.exception("Error loading staff queue status")
        return jsonify({
            "error": "Unable to load staff queue status"
        }), 500

    finally:
        conn.close()

@app.route('/feedback/<int:token_id>', methods=['GET', 'POST'])
def feedback(token_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    token = conn.execute("""
        SELECT token_id, user_id, status
        FROM tokens
        WHERE token_id = ?
        AND user_id = ?
    """, (token_id, session['user_id'])).fetchone()

    if not token or token['status'] != 'COMPLETED':
        conn.close()
        flash("Feedback is available only after checkout.")
        return redirect(url_for('dashboard'))

    existing = conn.execute("""
        SELECT feedback_id
        FROM feedback
        WHERE token_id = ?
    """, (token_id,)).fetchone()

    if existing:
        conn.close()
        flash("You have already submitted feedback.")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':

        rating = request.form.get('rating')
        comment = request.form.get('comment', '').strip()

        if not rating or not rating.isdigit() or not 1 <= int(rating) <= 5:
            conn.close()
            flash("Please select a valid rating.")
            return redirect(url_for('feedback', token_id=token_id))

        conn.execute("""
            INSERT INTO feedback (token_id, user_id, rating, comment)
            VALUES (?, ?, ?, ?)
        """, (token_id, session['user_id'], int(rating), comment))

        conn.commit()
        conn.close()

        flash("Thank you for your feedback!")
        return redirect(url_for('dashboard'))

    conn.close()
    return render_template('feedback.html')



@app.route('/product-request', methods=['GET', 'POST'])
def product_request():

    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    conn = get_db_connection()

    if request.method == 'POST':

        product_name = request.form.get(
            'product_name', ''
        ).strip()

        description = request.form.get(
            'description', ''
        ).strip()

        if not product_name:
            conn.close()
            flash("Please enter a product name.")
            return redirect(url_for('product_request'))

        conn.execute("""
            INSERT INTO product_requests
            (user_id, product_name, description)
            VALUES (?, ?, ?)
        """, (
            session['user_id'],
            product_name,
            description
        ))

        conn.commit()
        conn.close()

        flash("Your product request has been submitted!")
        return redirect(url_for('my_product_requests'))

    conn.close()
    return render_template('product_request.html')


@app.route('/my-product-requests')
def my_product_requests():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    requests = conn.execute("""
        SELECT request_id, product_name, description,
               status, created_at
        FROM product_requests
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (session['user_id'],)).fetchall()

    conn.close()

    return render_template(
        'my_product_requests.html',
        requests=requests
    )

@app.route('/staff/product-requests')
def staff_product_requests():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        user = conn.execute("""
            SELECT role FROM users
            WHERE user_id = ?
        """, (session['user_id'],)).fetchone()

        if not user or user['role'] != 'staff':
            flash("Staff access only!")
            return redirect(url_for('dashboard'))

        requests = conn.execute("""
            SELECT
                pr.request_id,
                pr.product_name,
                pr.description,
                pr.status,
                pr.created_at,
                u.name AS customer_name
            FROM product_requests pr
            JOIN users u ON pr.user_id = u.user_id
            ORDER BY pr.created_at DESC
        """).fetchall()

        return render_template(
            'staff_product_requests.html',
            requests=requests
        )

    finally:
        conn.close()


@app.route(
    '/staff/product-request/<int:request_id>',
    methods=['POST']
)
def update_product_request(request_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        user = conn.execute("""
            SELECT role FROM users
            WHERE user_id = ?
        """, (session['user_id'],)).fetchone()

        if not user or user['role'] != 'staff':
            flash("Staff access only!")
            return redirect(url_for('dashboard'))

        status = request.form.get('status', '').strip()

        allowed_statuses = [
            'PENDING',
            'REVIEWED',
            'ADDED TO STOCK'
        ]

        if status not in allowed_statuses:
            flash("Invalid request status.")
            return redirect(url_for('staff_product_requests'))

        result = conn.execute("""
            UPDATE product_requests
            SET status = ?
            WHERE request_id = ?
        """, (status, request_id))

        if result.rowcount == 0:
            flash("Product request not found.")
        else:
            conn.commit()
            flash("Product request updated successfully!")

        return redirect(url_for('staff_dashboard'))

    finally:
        conn.close()

@app.route('/api/member3_scheduling')
def member3_scheduling():

    # Staff authentication
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'staff':
            flash("Staff access only!")
            return redirect(url_for('dashboard'))

        # Get active and ready customers
        token_rows = conn.execute("""
            SELECT token_id, joined_at
            FROM tokens
            WHERE status = 'WAITING'
              AND readiness = 'READY'
            ORDER BY joined_at, token_id
            LIMIT 10
        """).fetchall()

        if not token_rows:
            return jsonify({
                "message": "No active ready customers",
                "total_customers": 0
            })

        # Estimated billing time: 240 seconds per customer
        burst_times = [240] * len(token_rows)

        # FCFS Scheduling
        fcfs_waiting = fcfs(burst_times)

        # SJF Scheduling
        sjf_results = sjf(burst_times)

        # Round Robin Scheduling (60-second quantum)
        rr_waiting = round_robin(burst_times, 60)

        # Calculate average waiting times
        fcfs_average = sum(fcfs_waiting) / len(fcfs_waiting)
        sjf_average = sum(
            item[2] for item in sjf_results
        ) / len(sjf_results)
        rr_average = sum(rr_waiting) / len(rr_waiting)

        return jsonify({
            "total_customers": len(token_rows),
            "estimated_billing_time_seconds": 240,
            "round_robin_quantum_seconds": 60,
            "fcfs": {
                "token_ids": [row['token_id'] for row in token_rows],
                "waiting_times": fcfs_waiting,
                "average_waiting_time": round(fcfs_average, 2)
            },
            "sjf": {
                "results": [
                    {
                        "token_id": token_rows[item[0] - 1]['token_id'],
                        "burst_time": item[1],
                        "waiting_time": item[2]
                    }
                    for item in sjf_results
                ],
                "average_waiting_time": round(sjf_average, 2)
            },
            "round_robin": {
                "token_ids": [row['token_id'] for row in token_rows],
                "waiting_times": rr_waiting,
                "average_waiting_time": round(rr_average, 2)
            }
        })

    finally:
        conn.close()


@app.route('/cpu_scheduling')
def cpu_scheduling_dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    try:
        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()

        if not user or user['role'] != 'staff':
            return jsonify({"error": "Staff access only"}), 403

        token_rows = conn.execute("""
            SELECT token_id, status, readiness, ready_at, counter
            FROM tokens
            ORDER BY token_id
        """).fetchall()

        metrics = get_queue_metrics(conn)

        schedule = schedule_from_smartq(
            token_rows,
            list(metrics.values())
        )

        counter_averages = {}

        for counter in (1, 2):

            counter_customers = [
                item for item in schedule
                if item["counter"] == counter
            ]

            average_waiting = (
                sum(item["waiting_time"] for item in counter_customers)
                / len(counter_customers)
                if counter_customers else 0
            )

            counter_averages[str(counter)] = round(
                average_waiting, 2
            )

        average_waiting_time = (
            sum(item["waiting_time"] for item in schedule)
            / len(schedule)
            if schedule else 0
        )

        return jsonify({
            "algorithm": "Non-Preemptive Priority Scheduling",
            "scheduled_customers": schedule,
            "total_customers": len(schedule),
            "average_waiting_time_seconds": round(
                average_waiting_time, 2
            ),
            "counter_average_waiting_times": counter_averages
        })

    except Exception:
        app.logger.exception("CPU scheduling error")
        return jsonify({
            "error": "Unable to calculate CPU scheduling"
        }), 500

    finally:
        conn.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)