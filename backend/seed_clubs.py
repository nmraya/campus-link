import json
import secrets
from pathlib import Path
from werkzeug.security import generate_password_hash
from app import app
from database import db, User, Club

DIRECTORY_EMAIL = 'directory@campuslink.invalid'
DIRECTORY_USERNAME = 'CampusLink Directory'


def seed_clubs():
    rows = json.loads(Path(__file__).with_name('catlife_clubs.json').read_text(encoding='utf-8'))
    with app.app_context():
        db.create_all()
        try:
            directory = User.query.filter_by(email=DIRECTORY_EMAIL).first()
            if directory is None:
                directory = User(username=DIRECTORY_USERNAME, email=DIRECTORY_EMAIL,
                                 password_hash=generate_password_hash(secrets.token_hex(32)))
                db.session.add(directory)
                db.session.flush()
            # Replace only the old imported directory entries.
            removed = Club.query.filter_by(user_id=directory.id).delete()
            for row in rows:
                db.session.add(Club(user_id=directory.id, **row))
            db.session.commit()
            print(f'Replaced {removed} previous directory listings.')
            print(f'Imported {len(rows)} CatLife organizations.')
        except Exception:
            db.session.rollback()
            raise


if __name__ == '__main__':
    seed_clubs()
