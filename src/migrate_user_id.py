"""
Add contacts.user_id and make phone_hash unique per user (not globally).

Everything runs in one transaction: any error rolls back all changes.
Back up the database before running.
"""

import sys

from sqlalchemy import text

from src.database import engine


def migrate(owner_username: str | None = None):
    with engine.begin() as conn:
        # جدول users باید وجود داشته باشد (create_all آن را می‌سازد)
        conn.execute(text(
            "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS user_id INTEGER "
            "REFERENCES users(id) ON DELETE CASCADE"
        ))
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_contacts_user_id ON contacts (user_id)"))

        # مخاطبین قدیمی را به یک کاربر بده
        orphans = conn.execute(text("SELECT COUNT(*) FROM contacts WHERE user_id IS NULL")).scalar()

        if orphans:
            if not owner_username:
                raise SystemExit(
                    f"{orphans} contacts have no owner. "
                    "Run: python -m src.migrate_user_id <username>"
                )

            owner_id = conn.execute(
                text("SELECT id FROM users WHERE username = :u"),
                {"u": owner_username.lower()},
            ).scalar()

            if owner_id is None:
                raise SystemExit(f"User '{owner_username}' not found. Register first.")

            conn.execute(
                text("UPDATE contacts SET user_id = :uid WHERE user_id IS NULL"),
                {"uid": owner_id},
            )

        conn.execute(text("ALTER TABLE contacts ALTER COLUMN user_id SET NOT NULL"))
        conn.execute(text("ALTER TABLE contacts ALTER COLUMN phone_hash SET NOT NULL"))

        # unique سراسری قبلی را بردار و به‌جایش unique ترکیبی بگذار
        conn.execute(text("DROP INDEX IF EXISTS ix_contacts_phone_hash"))
        conn.execute(text("ALTER TABLE contacts DROP CONSTRAINT IF EXISTS contacts_phone_hash_key"))
        conn.execute(text("CREATE INDEX ix_contacts_phone_hash ON contacts (phone_hash)"))

        conn.execute(text("ALTER TABLE contacts DROP CONSTRAINT IF EXISTS uq_contacts_user_phone_hash"))
        conn.execute(text(
            "ALTER TABLE contacts ADD CONSTRAINT uq_contacts_user_phone_hash "
            "UNIQUE (user_id, phone_hash)"
        ))

    print("Migration completed.")


if __name__ == "__main__":
    migrate(sys.argv[1] if len(sys.argv) > 1 else None)