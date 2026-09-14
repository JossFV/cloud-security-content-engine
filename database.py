import sqlite3


def save_post(category, topic, title, content, status, created_at):
    connection = sqlite3.connect("content_engine.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            topic TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        INSERT INTO posts (
            category,
            topic,
            title,
            content,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        category,
        topic,
        title,
        content,
        status,
        created_at
    ))

    connection.commit()
    connection.close()

def get_posts():
    connection = sqlite3.connect("content_engine.db")
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM posts")

    posts = cursor.fetchall()

    connection.close()

    return posts
