from app import app
from database import db
from sqlalchemy import inspect, text

columns = {
    "interests": "VARCHAR(500)",
    "sleep_schedule": "VARCHAR(30)",
    "cleanliness": "VARCHAR(30)",
    "noise_preference": "VARCHAR(30)",
    "guest_preference": "VARCHAR(30)",
    "move_in_date": "VARCHAR(20)"
}

with app.app_context():
    db.create_all()

    inspector = inspect(db.engine)

    existing = {
        column["name"]
        for column in inspector.get_columns(
            "roommate_listing"
        )
    }

    with db.engine.begin() as connection:
        for name, datatype in columns.items():
            if name not in existing:
                connection.execute(text(
                    f"ALTER TABLE roommate_listing "
                    f"ADD COLUMN {name} {datatype} "
                    f"NOT NULL DEFAULT ''"
                ))

                print(f"Added column: {name}")
            else:
                print(f"Already exists: {name}")

    print("Roommate database migration complete.")