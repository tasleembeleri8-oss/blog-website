from flask import Flask, render_template, request, redirect, url_for, session
from models import db, Post, Category

app = Flask(__name__)
app.secret_key="mysecret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ---------- HOME PAGE ----------
@app.route('/')
def index():
    posts = Post.query.order_by(Post.date.desc()).all()
    count = Post.query.count()
    return render_template('index.html', posts=posts, count=count)

# ---------- VIEW SINGLE POST ----------
@app.route('/post/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('post.html', post=post)

# ---------- CREATE POST ----------
@app.route('/create', methods=['GET', 'POST'])
def create_post():
    if not session.get('admin'):
        return redirect(url_for('login'))
    categories = Category.query.all()

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = request.form['author']
        category_id = request.form['category']

        post = Post(title=title, content=content, author=author, category_id=category_id)
        db.session.add(post)
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('create_post.html', categories=categories)

# ---------- DELETE POST ----------
@app.route('/delete/<int:id>')
def delete_post(id):
    if not session.get('admin'):
        return redirect(url_for('login'))
    post = Post.query.get(id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_post(id):
    if not session.get('admin'):
        return redirect(url_for('login'))
    post = Post.query.get_or_404(id)
    categories = Category.query.all()

    if request.method == 'POST':
        post.title = request.form['title']
        post.content = request.form['content']
        post.author = request.form['author']
        post.category_id = request.form['category']

        db.session.commit()
        return redirect(url_for('view_post', id=post.id))

    return render_template('edit_post.html', post=post, categories=categories)

# ---------- SEARCH ----------
@app.route('/search')
def search():
    keyword = request.args.get('keyword')
    posts = Post.query.filter(Post.title.contains(keyword)).all()
    return render_template('index.html', posts=posts)

# ---------- CATEGORY FILTER ----------
@app.route('/category/<int:id>')
def category(id):
    posts = Post.query.filter_by(category_id=id).all()
    return render_template('category.html', posts=posts)

# ---------- CREATE DATABASE ----------
with app.app_context():
    db.create_all()
# -------- ADMIN LOGIN --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "1234":
            session['admin'] = True
            return redirect(url_for('index'))
        else:
            return "Invalid Login"

    return render_template('login.html')
@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
