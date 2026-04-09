from flask import Flask, render_template, request, redirect, url_for
import psycopg2

from werkzeug.security import generate_password_hash, check_password_hash
from flask import session

import os

app = Flask(__name__)


app.secret_key = "mysecret123"

# PostgreSQL connection
def get_db_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="storemybook",
        user="postgres",
        password="omkar@22"  
    )
    return conn


# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# LOGIN PAGE
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            (username, password, 'user')
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor()

        # 🔥 IMPORTANT: no password in SQL
        cur.execute("SELECT id, username, password, role FROM users WHERE username=%s", (username,))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user and check_password_hash(user[2], password):

            session.clear()

            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[3]

            print("LOGIN SUCCESS:", session)

            if user[3] == 'admin':
                return redirect(url_for('admin_panel'))

            return redirect(url_for('home'))

        else:
            print("LOGIN FAILED")
            return "Invalid Username or Password"

    return render_template('login.html')    

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/admin')
def admin_panel():
    if session.get('role') == 'admin':
        return render_template('admin.html')
    return "Access Denied"

@app.route('/profile')
def profile():
    if not session.get('user_id'):
        return redirect(url_for('login'))

    return render_template('profile.html')  

@app.route('/view_users')
def view_users():
    # 🔐 Only admin can access
    if session.get('role') != 'admin':
        return "Access Denied"

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, username, role FROM users")
    users = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('view_users.html', users=users)

@app.route('/make_admin/<int:id>')
def make_admin(id):
    if session.get('role') != 'admin':
        return "Access Denied"

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("UPDATE users SET role='admin' WHERE id=%s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('view_users'))

@app.route('/delete_user/<int:id>')
def delete_user(id):
    if session.get('role') != 'admin':
        return "Access Denied"

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM users WHERE id=%s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('view_users'))        



@app.route('/book/<name>')
def book_detail(name):

    books = {
        "atomic-habits": {
            "title": "Atomic Habits",
            "price": 299,
            "image": "book5.webp",
            "desc": "Build good habits and break bad ones."
        },
        "ikigai": {
            "title": "Ikigai",
            "price": 249,
            "image": "book1.webp",
            "desc": "Find your purpose in life."
        },
        "the-psychology-of-money": {
            "title": "The Psychology of Money",
            "price": 279,
            "image": "book3.webp",
            "desc": "Understand how money works."
        },
        "deep-work": {
            "title": "Deep Work",
            "price": 199,
            "image": "book5.webp",
            "desc": "Focus deeply and achieve success."
        },
        "rich-dad-poor-dad": {
            "title": "Rich Dad Poor Dad",
            "price": 259,
            "image": "book8.webp",
            "desc": "Learn the secrets of wealth building."
        },
         "think-straight": {
            "title": "Think Straight",
            "price": 289,
            "image": "book6.webp",
            "desc": "Develop a clear and rational mindset."
        },
            "the-silent-patient":{
            "title": "The Silent Patient",
            "price": 269,
            "image": "book7.webp",
            "desc": "A psychological thriller about a mysterious patient."
        },
            "start-with-why":{
            "title": "Start With Why",
            "price": 279,
            "image": "book9.webp",
            "desc": "Discover the power of purpose-driven leadership."
        }
    }

    book = books.get(name)

    return render_template('book_detail.html', book=book)
    
cart_items = []   # temporary cart (no database)

# ADD TO CART
@app.route('/add_to_cart/<name>')
def add_to_cart(name):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("INSERT INTO cart (product) VALUES (%s)", (name,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('cart_page'))


# CART PAGE
@app.route('/cart')
def cart_page():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, product FROM cart")
    rows = cur.fetchall()

    cur.close()
    conn.close()

    cart = []
    for row in rows:
        cart.append({
            "id": row[0],
            "product": row[1]
        })

    return render_template('cart.html', cart=cart)

@app.route('/delete_cart/<int:id>')
def delete_cart(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM cart WHERE id = %s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('cart_page'))    


# CHECKOUT PAGE
@app.route('/checkout/<name>')
def checkout(name):
    return render_template('checkout.html', name=name)

from flask import request

orders = []   # temporary storage

# PLACE ORDER
@app.route('/place_order', methods=['POST'])
def place_order():
    product = request.form['product']
    customer = request.form['customer']
    address = request.form['address']
    phone = request.form['phone']

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
    "INSERT INTO orders (product, customer, address, phone, user_id) VALUES (%s, %s, %s, %s, %s)",
    (product, customer, address, phone, session['user_id'])
)

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('orders_page'))

# store orders (if not already)
orders = []

# ORDERS PAGE
@app.route('/orders')
def orders_page():
    # 🔐 ensure login
    if not session.get('user_id'):
        return redirect(url_for('login'))

    conn = get_db_connection()
    cur = conn.cursor()

    # ✅ ONLY current user's orders
    cur.execute(
        "SELECT id, product, customer, address, phone FROM orders WHERE user_id=%s",
        (session['user_id'],)
    )

    rows = cur.fetchall()

    cur.close()
    conn.close()

    orders = []
    for row in rows:
        orders.append({
            "id": row[0],
            "product": row[1],
            "customer": row[2],
            "address": row[3],
            "phone": row[4]
        })

    return render_template('orders.html', orders=orders)

@app.route('/delete_order/<int:id>')
def delete_order(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM orders WHERE id = %s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('orders_page'))


@app.route('/delete_all_orders')
def delete_all_orders():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM orders")

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('orders_page')) 

@app.route('/add_to_wishlist/<name>')
def add_to_wishlist(name):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("INSERT INTO wishlist (product) VALUES (%s)", (name,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('wishlist_page'))    

@app.route('/wishlist')
def wishlist_page():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, product FROM wishlist")
    rows = cur.fetchall()

    cur.close()
    conn.close()

    wishlist = []
    for row in rows:
        wishlist.append({
            "id": row[0],
            "product": row[1]
        })

    return render_template('wishlist.html', wishlist=wishlist)

@app.route('/delete_wishlist/<int:id>')
def delete_wishlist(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM wishlist WHERE id = %s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('wishlist_page'))    

@app.route('/move_to_cart/<int:id>/<name>')
def move_to_cart(id, name):
    conn = get_db_connection()
    cur = conn.cursor()

    # add to cart
    cur.execute("INSERT INTO cart (product) VALUES (%s)", (name,))

    # remove from wishlist
    cur.execute("DELETE FROM wishlist WHERE id = %s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('wishlist_page'))  

@app.route('/search')
def search():
    query = request.args.get('query')

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM books WHERE name ILIKE %s",
        ('%' + query + '%',)
    )

    books = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('search.html', results=books, query=query)
    
@app.route('/category/<name>')
def category(name):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM books WHERE category = %s", (name,))
    books = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('category.html', books=books, category=name)

@app.route('/category/<name>')
def show_category(name):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM books WHERE category = %s", (name,))
    books = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('category.html', books=books, category=name)

@app.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form['email']

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("INSERT INTO subscribers (email) VALUES (%s)", (email,))
        conn.commit()
        message = "✅ Subscribed successfully!"
    except:
        message = "⚠️ Email already exists!"

    cur.close()
    conn.close()

    return render_template('index.html', message=message)  

from werkzeug.security import generate_password_hash

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        category = request.form['category']

        image_file = request.files['image']

        # Save image to static/images
        image_path = os.path.join('static', image_file.filename)
        image_file.save(image_path)

        # Save path in DB
        db_path = '/' + image_path   # for HTML use

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO books (name, price, image, category) VALUES (%s, %s, %s, %s)",
            (name, price, db_path, category)
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect(url_for('admin_panel'))

    return render_template('add_book.html')

@app.route('/delete_book')
def delete_book():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM books")
    books = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('delete_book.html', books=books)


@app.route('/delete_book/<int:id>')
def delete_book_action(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM books WHERE id=%s", (id,))
    conn.commit()

    cur.close()
    conn.close()

    return redirect(url_for('delete_book')) 
    

@app.route('/admin/orders')
def admin_orders():
    # 🔐 only admin allowed
    if session.get('role') != 'admin':
        return "Access Denied"

    conn = get_db_connection()
    cur = conn.cursor()

    # 🔥 fetch all orders with user info
    cur.execute("""
        SELECT orders.id, orders.product, orders.customer,
               orders.address, orders.phone, users.username
        FROM orders
        JOIN users ON orders.user_id = users.id
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    orders = []
    for row in rows:
        orders.append({
            "id": row[0],
            "product": row[1],
            "customer": row[2],
            "address": row[3],
            "phone": row[4],
            "username": row[5]
        })

    return render_template('admin_orders.html', orders=orders)

@app.route('/admin/delete_order/<int:id>')
def delete_order_admin(id):
    if session.get('role') != 'admin':
        return "Access Denied"

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM orders WHERE id=%s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('admin_orders'))     


from flask import session

@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    if 'user_id' not in session:
        return redirect('/login')

    message = request.form['message']

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO feedback (message, user_id) VALUES (%s, %s)",
        (message, session['user_id'])
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/')

  
    
@app.route('/admin/feedback')
def view_feedback():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT feedback.id, feedback.message, users.username, feedback.created_at
        FROM feedback
        JOIN users ON feedback.user_id = users.id
        ORDER BY feedback.id DESC
    """)

    feedbacks = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('admin_feedback.html', feedbacks=feedbacks)

@app.route('/delete_feedback/<int:id>', methods=['POST'])
def delete_feedback(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM feedback WHERE id = %s", (id,))
    conn.commit()

    cur.close()
    conn.close()

    return redirect('/admin/feedback')

@app.route('/my_feedback')
def my_feedback():
    if 'user_id' not in session or 'admin' in session:
        return redirect('/')

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT message, created_at
        FROM feedback
        WHERE user_id = %s
        ORDER BY id DESC
    """, (session['user_id'],))

    feedbacks = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('my_feedback.html', feedbacks=feedbacks)                     

# RUN
if __name__ == '__main__':
    app.run(debug=True)