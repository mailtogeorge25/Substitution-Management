import sys
import os
import config
import database

def execute_sql_file(filepath="schema.sql"):
    """Parse and execute all statements in a .sql file."""
    if not os.path.exists(filepath):
        print(f"❌ SQL file '{filepath}' not found.")
        return False, f"File {filepath} not found"

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    statements = []
    current_stmt = []
    for line in content.splitlines():
        line_strip = line.strip()
        if not line_strip or line_strip.startswith("--"):
            continue
        current_stmt.append(line)
        if line_strip.endswith(";"):
            statements.append("\n".join(current_stmt))
            current_stmt = []

    conn = database.get_connection(include_db=False)
    cursor = conn.cursor()
    for stmt in statements:
        stmt_clean = stmt.strip()
        if stmt_clean:
            cursor.execute(stmt_clean)
    conn.commit()
    cursor.close()
    conn.close()
    return True, f"Successfully executed {len(statements)} SQL statements from {filepath}."

def main():
    print("=" * 65)
    print("   Good Shepherd's Central School - Automated Database Setup")
    print("=" * 65)
    cfg = config.get_db_config()
    print(f"Connecting to MySQL on host: {cfg.get('host')}")
    print(f"Database: {cfg.get('database')}")
    print(f"User: {cfg.get('user')}")

    force_reset = "--force" in sys.argv or "--reset" in sys.argv

    try:
        # Check if database and timetable table already exist with data
        existing_count = 0
        try:
            res = database.fetch_one("SELECT COUNT(*) as cnt FROM timetable;")
            if res:
                existing_count = res["cnt"]
        except Exception:
            existing_count = 0

        if existing_count > 0 and not force_reset:
            print(f"\n✔ Database already contains {existing_count} timetable entries.")
            print("✔ Existing data preserved! (To force re-import schema.sql, run: python setup_db.py --force)")
        else:
            print("\nImporting schema and full data from schema.sql...")
            ok, msg = execute_sql_file("schema.sql")
            if not ok:
                raise Exception(msg)
            print(f"✔ {msg}")

        # Summary of final state
        t_count = database.fetch_one("SELECT COUNT(*) as cnt FROM teachers;")["cnt"]
        u_count = database.fetch_one("SELECT COUNT(*) as cnt FROM users;")["cnt"]
        tt_count = database.fetch_one("SELECT COUNT(*) as cnt FROM timetable;")["cnt"]

        print(f"\nDatabase Status: {t_count} Teachers | {u_count} Users | {tt_count} Timetable Slots")
        print("Database is 100% ready! You can now launch the Admin app or Web portal.")

    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        print("Please verify your db_config.json settings and MySQL credentials.")
        sys.exit(1)

if __name__ == "__main__":
    main()
