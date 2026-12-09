"""
Manual SQL migration script to preserve existing data.
"""

from sqlalchemy import text
from src.database import engine
from src.encryption import encrypt_string
import hashlib


def migrate_add_columns():
    """Add new columns / resize existing ones."""
    statements = [
        ("phone_hash column", "ALTER TABLE contacts ADD COLUMN IF NOT EXISTS phone_hash VARCHAR(64);"),
        ("email column size", "ALTER TABLE contacts ALTER COLUMN email TYPE VARCHAR(500);"),
        ("address column size", "ALTER TABLE contacts ALTER COLUMN address TYPE VARCHAR(1000);"),
        ("note column size", "ALTER TABLE contacts ALTER COLUMN note TYPE VARCHAR(2000);"),
    ]

    for label, sql in statements:
        print(f"📝 Updating {label}...")
        with engine.begin() as conn:
            try:
                conn.execute(text(sql))
                print(f"✅ {label} done")
            except Exception as e:
                print(f"⚠️  {label}: {e}")


def migrate_data():
    """Migrate existing data to the new format."""

    with engine.begin() as conn:  # یک تراکنش؛ اگر خطا بدهد همه rollback می‌شود
        print("\n📊 Fetching existing contacts...")
        contacts = conn.execute(
            text("SELECT id, phone, email, address, note FROM contacts WHERE phone_hash IS NULL")
        ).fetchall()

        if not contacts:
            print("ℹ️  No contacts to migrate")
            return

        print(f"📝 Migrating {len(contacts)} contacts...\n")

        update_query = text("""
            UPDATE contacts
            SET phone_hash = :phone_hash,
                email = :email,
                address = :address,
                note = :note
            WHERE id = :id
        """)

        for contact_id, phone, email, address, note in contacts:
            conn.execute(update_query, {
                "phone_hash": hashlib.sha256(phone.encode()).hexdigest(),
                "email": encrypt_string(email) if email else None,
                "address": encrypt_string(address) if address else None,
                "note": encrypt_string(note) if note else None,
                "id": contact_id,
            })
            print(f"  ✅ Migrated contact ID {contact_id}")

        print("\n✅ All contacts migrated successfully")


def add_constraints():
    """Add unique constraint on phone_hash."""

    with engine.begin() as conn:
        print("\n📝 Adding unique constraint to phone_hash...")
        try:
            conn.execute(text("""
                ALTER TABLE contacts
                ADD CONSTRAINT contacts_phone_hash_unique UNIQUE (phone_hash);
            """))
            print("✅ Unique constraint added")
        except Exception as e:
            print(f"⚠️  Constraint might already exist: {e}")

    with engine.begin() as conn:
        print("\n📝 Adding index to phone_hash...")
        try:
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_contacts_phone_hash
                ON contacts (phone_hash);
            """))
            print("✅ Index added")
        except Exception as e:
            print(f"⚠️  Index might already exist: {e}")

    with engine.begin() as conn:
        print("\n📝 Removing unique constraint from phone...")
        try:
            conn.execute(text("""
                ALTER TABLE contacts
                DROP CONSTRAINT IF EXISTS contacts_phone_key;
            """))
            print("✅ Unique constraint removed from phone")
        except Exception as e:
            print(f"⚠️  {e}")


if __name__ == "__main__":
    print("🔄 Starting database migration...")
    print("=" * 50)

    try:
        migrate_add_columns()
        migrate_data()
        add_constraints()

        print("\n" + "=" * 50)
        print("✨ Migration completed successfully!")
        print("\n⚠️  IMPORTANT: Backup your secret.key file!")
        print("   Without it, you cannot decrypt existing data.")

    except Exception as e:
        print(f"\n❌ Migration failed: {e}")