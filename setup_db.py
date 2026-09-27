import sys
import config
import database

def main():
    print("=" * 55)
    print("   Good Shepherd's Central School - Database Setup")
    print("=" * 55)
    cfg = config.get_db_config()
    print(f"Connecting to MySQL on host: {cfg.get('host')}")
    print(f"Database: {cfg.get('database')}")
    print(f"User: {cfg.get('user')}")

    try:
        database.init_database()
        print("✔ Database tables created or verified successfully.")
        database.seed_sample_data()
        print("✔ 46 Teachers and initial timetable slots seeded successfully!")
        print("\nDatabase is 100% ready! You can now launch the web app.")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        print("Please verify your db_config.json settings and MySQL credentials.")
        sys.exit(1)

if __name__ == "__main__":
    main()
