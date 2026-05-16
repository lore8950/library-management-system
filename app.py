from flask import Flask, render_template, request, redirect, url_for, session, flash
import MySQLdb
import MySQLdb.cursors
from config import Config, MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
from functools import wraps
import re
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Database connection function
def get_db_connection():
    return MySQLdb.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        passwd=MYSQL_PASSWORD,
        db=MYSQL_DATABASE,
        cursorclass=MySQLdb.cursors.DictCursor
    )

# Decorator to check if user is logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'loggedin' not in session:
            flash('Please login first!', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Decorator to check if user is admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'loggedin' not in session or session['role'] != 'admin':
            flash('Admin access required!', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Home page
@app.route('/')
def index():
    if 'loggedin' in session:
        if session['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return render_template('index.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please fill all fields!', 'danger')
            return redirect(url_for('login'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = %s AND password = %s', (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            session['loggedin'] = True
            session['id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome {username}!', 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not username or not email or not password or not confirm_password:
            flash('Please fill all fields!', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters!', 'danger')
            return redirect(url_for('register'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)',
                         (username, email, password, 'student'))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except MySQLdb.IntegrityError:
            flash('Username or email already exists!', 'danger')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('register.html')

# Admin Dashboard
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute('SELECT COUNT(*) as total FROM books')
    total_books = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM users WHERE role = "student"')
    total_students = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM borrowing WHERE status = "borrowed"')
    borrowed_books = cursor.fetchone()['total']
    
    cursor.execute('SELECT * FROM books LIMIT 10')
    books = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin_dashboard.html', 
                         total_books=total_books,
                         total_students=total_students,
                         borrowed_books=borrowed_books,
                         books=books)

# Student Dashboard
@app.route('/student/dashboard')
@login_required
def student_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get borrowed books
    cursor.execute('''SELECT b.*, br.borrow_date, br.id as borrow_id 
                     FROM borrowing br 
                     JOIN books b ON br.book_id = b.id 
                     WHERE br.user_id = %s AND br.status = "borrowed"''', (session['id'],))
    borrowed_books = cursor.fetchall()
    
    # Get available books count
    cursor.execute('SELECT COUNT(*) as total FROM books WHERE available > 0')
    available_books = cursor.fetchone()['total']
    
    cursor.close()
    conn.close()
    
    return render_template('student_dashboard.html',
                         borrowed_books=borrowed_books,
                         available_books=available_books)

# View all books
@app.route('/books')
@login_required
def view_books():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM books')
    books = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('view_books.html', books=books)

# Add book (Admin)
@app.route('/admin/add_book', methods=['GET', 'POST'])
@login_required
@admin_required
def add_book():
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        isbn = request.form.get('isbn')
        quantity = request.form.get('quantity')
        category = request.form.get('category')
        description = request.form.get('description')
        
        if not title or not author or not quantity:
            flash('Please fill required fields!', 'danger')
            return redirect(url_for('add_book'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''INSERT INTO books (title, author, isbn, quantity, available, category, description)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                         (title, author, isbn, quantity, quantity, category, description))
            conn.commit()
            flash('Book added successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        except MySQLdb.IntegrityError:
            flash('ISBN already exists!', 'danger')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('add_book.html')

# Search books
@app.route('/search', methods=['GET', 'POST'])
@login_required
def search_books():
    books = []
    if request.method == 'POST':
        search_query = request.form.get('search')
        
        if search_query:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''SELECT * FROM books WHERE title LIKE %s OR author LIKE %s''',
                         (f'%{search_query}%', f'%{search_query}%'))
            books = cursor.fetchall()
            cursor.close()
            conn.close()
    
    return render_template('search_books.html', books=books)

# Borrow book
@app.route('/borrow/<int:book_id>')
@login_required
def borrow_book(book_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if book is available
    cursor.execute('SELECT * FROM books WHERE id = %s', (book_id,))
    book = cursor.fetchone()
    
    if not book or book['available'] <= 0:
        flash('Book not available!', 'danger')
        return redirect(url_for('view_books'))
    
    # Add borrow record
    cursor.execute('''INSERT INTO borrowing (user_id, book_id, status)
                     VALUES (%s, %s, "borrowed")''', (session['id'], book_id))
    
    # Update book availability
    cursor.execute('UPDATE books SET available = available - 1 WHERE id = %s', (book_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Book borrowed successfully!', 'success')
    return redirect(url_for('student_dashboard'))

# Return book
@app.route('/return/<int:borrow_id>')
@login_required
def return_book(borrow_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get borrow record
    cursor.execute('SELECT * FROM borrowing WHERE id = %s', (borrow_id,))
    borrow = cursor.fetchone()
    
    if not borrow or borrow['user_id'] != session['id']:
        flash('Invalid request!', 'danger')
        return redirect(url_for('student_dashboard'))
    
    # Update borrow status
    cursor.execute('UPDATE borrowing SET status = "returned", return_date = NOW() WHERE id = %s', (borrow_id,))
    
    # Update book availability
    cursor.execute('UPDATE books SET available = available + 1 WHERE id = %s', (borrow['book_id'],))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Book returned successfully!', 'success')
    return redirect(url_for('student_dashboard'))

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
