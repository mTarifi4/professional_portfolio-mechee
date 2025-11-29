import os

from flask import Flask
from models import db, User

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "a secret key"
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    return 'Hello from Flask!'


@app.route('/test-db')
def test_db():
    try:
        import random
        import string
        
        random_suffix = ''.join(random.choices(string.ascii_lowercase, k=5))
        test_username = f"testuser_{random_suffix}"
        test_email = f"{test_username}@example.com"
        
        new_user = User(username=test_username, email=test_email)
        db.session.add(new_user)
        db.session.commit()
        
        users = User.query.all()
        user_list = [f"ID: {u.id}, Username: {u.username}, Email: {u.email}" for u in users]
        
        return f"""
        <h1>PostgreSQL Integration Test</h1>
        <h2>Success!</h2>
        <p><strong>Created user:</strong> {test_username}</p>
        <h3>All users in database ({len(users)} total):</h3>
        <ul>
            {''.join(f'<li>{u}</li>' for u in user_list)}
        </ul>
        <p><a href="/test-db">Add another test user</a></p>
        <p><a href="/clear-db">Clear all test users</a></p>
        """
    except Exception as e:
        return f"<h1>Database Error</h1><p>{str(e)}</p>"


@app.route('/clear-db')
def clear_db():
    try:
        count = User.query.count()
        User.query.delete()
        db.session.commit()
        return f"""
        <h1>Database Cleared</h1>
        <p>Deleted {count} users from the database.</p>
        <p><a href="/test-db">Run test again</a></p>
        """
    except Exception as e:
        return f"<h1>Database Error</h1><p>{str(e)}</p>"


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
