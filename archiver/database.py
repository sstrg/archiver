import psycopg2
import bcrypt


class Database:

    def __init__(self):

        self.connection = psycopg2.connect(
            host="localhost",
            database="archiver_db",
            user="postgres",
            password="",
            port="5432"
        )

        self.cursor = self.connection.cursor()

    def register_user(self, username, password):

        self.cursor.execute(
            "SELECT id FROM users WHERE username=%s",
            (username,)
        )

        if self.cursor.fetchone():
            return False

        hashed = bcrypt.hashpw(
            password.encode(),
            bcrypt.gensalt()
        ).decode()

        self.cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, hashed)
        )

        self.connection.commit()

        return True

    def login_user(self, username, password):

        self.cursor.execute(
            "SELECT id, password_hash FROM users WHERE username=%s",
            (username,)
        )

        user = self.cursor.fetchone()

        if not user:
            return None

        user_id = user[0]
        password_hash = user[1]

        if bcrypt.checkpw(password.encode(), password_hash.encode()):
            return user_id

        return None

    def save_history(self, user_id, archive_name, operation_type, file_count):

        self.cursor.execute(
            """
            INSERT INTO archive_history
            (user_id, archive_name, operation_type, file_count)
            VALUES (%s, %s, %s, %s)
            """,
            (
                user_id,
                archive_name,
                operation_type,
                file_count
            )
        )

        self.connection.commit()

    def get_history(self, user_id):

        self.cursor.execute(
            """
            SELECT archive_name,
                   operation_type,
                   file_count,
                   created_at
            FROM archive_history
            WHERE user_id=%s
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        return self.cursor.fetchall()