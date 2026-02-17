from backend.db import get_connection

def seed_data():
    conn = get_connection()
    cur = conn.cursor()

    # Companies
    cur.execute("INSERT INTO company (name, domain) VALUES (?, ?)", ("Incedo", "incedo.com"))
    cur.execute("INSERT INTO company (name, domain) VALUES (?, ?)", ("Acme Corp", "acme.com"))

    # Users
    cur.execute(
        "INSERT INTO users (company_id, name, email, role) VALUES (?, ?, ?, ?)",
        (1, "Alok Yadav", "alok@incedo.com", "EMPLOYEE")
    )

    cur.execute(
        "INSERT INTO users (company_id, name, email, role) VALUES (?, ?, ?, ?)",
        (1, "Rahul Manager", "rahul@incedo.com", "MANAGER")
    )

    cur.execute(
        "INSERT INTO users (company_id, name, email, role) VALUES (?, ?, ?, ?)",
        (1, "Neha HR", "neha@incedo.com", "HR")
    )

    cur.execute(
        "INSERT INTO users (company_id, name, email, role) VALUES (?, ?, ?, ?)",
        (2, "John Doe", "john@acme.com", "EMPLOYEE")
    )

    conn.commit()
    conn.close()
