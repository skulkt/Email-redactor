import os
import sqlite3

DB_NAME = "email.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    db_exists = os.path.exists(DB_NAME)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("PRAGMA foreign_keys = ON;")

    if not db_exists:
        cur.execute(
            """
            create table templates(
                id integer primary key autoincrement,
                name text not null,
                html text not null,
                keys text not null
            );
            """
        )

        cur.execute(
            """
            create table options (
                id integer primary key autoincrement,
                template_id integer not null,
                text text not null,
                foreign key (template_id)
                    references templates(id)
                    on delete cascade
                    on update cascade
            );
            """
        )

        conn.commit()

    conn.close()


def save_template_to_db(name, html, keys):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("PRAGMA foreign_keys = ON;")

    cur.execute(
        "INSERT INTO templates (name, html, keys) VALUES (?, ?, ?)",
        (name, html, keys),
    )

    conn.commit()
    conn.close()


def get_template_options_from_db(template_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("PRAGMA foreign_keys = ON;")

    cur.execute("SELECT text FROM options WHERE template_id = ?", (template_id,))
    rows = cur.fetchall()

    options = [row[0] for row in rows]

    conn.close()

    return options


def get_template_keys_from_db(template_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("PRAGMA foreign_keys = ON;")

    cur.execute("SELECT keys FROM templates WHERE id = ?", (template_id,))
    rows = cur.fetchall()

    keys = None
    for row in rows:
        keys = row[0].split(",")

    conn.close()

    return keys


def save_options_to_db(options, template_id):
    conn = get_connection()
    cur = conn.cursor()

    for option in options:
        cur.execute(
            "INSERT INTO options (template_id, text) VALUES (?, ?)",
            (template_id, str(option)),
        )

    conn.commit()
    conn.close()


def get_templates():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, name, html FROM templates")
    templates = cur.fetchall()

    conn.close()

    return templates
