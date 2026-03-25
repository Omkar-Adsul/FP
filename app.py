from flask import Flask, render_template, request, redirect, url_for
import psycopg2

app = Flask(__name__)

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
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user:
            return redirect(url_for('home'))
        else:
            return "Invalid Username or Password"

    return render_template('login.html')


# REGISTER
@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users (username, password) VALUES (%s, %s)",
        (username, password)
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for('login'))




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
        "psychology-money": {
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
    cart_items.append(name)
    return redirect(url_for('cart'))


# CART PAGE
@app.route('/cart')
def cart():
    return render_template('cart.html', cart=cart_items)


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

    order = {
        "product": product,
        "customer": customer,
        "address": address,
        "phone": phone
    }

    orders.append(order)

    return render_template('order_success.html', order=order)    
# RUN
if __name__ == '__main__':
    app.run(debug=True)

