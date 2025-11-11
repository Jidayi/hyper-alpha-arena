"""
Database migration: Add Hyperliquid real trading fields
Run this once to add new columns to accounts table
"""
from sqlalchemy import text
from database.connection import SessionLocal

def migrate():
    """Add Hyperliquid trading fields to accounts table"""
    db = SessionLocal()

    try:
        # Add columns for real trading
        migrations = [
            # Trading mode: 'paper' or 'real'
            "ALTER TABLE accounts ADD COLUMN IF NOT EXISTS trading_mode VARCHAR(10) DEFAULT 'paper'",

            # Hyperliquid private key (encrypted recommended)
            "ALTER TABLE accounts ADD COLUMN IF NOT EXISTS hyperliquid_private_key VARCHAR(500) DEFAULT NULL",

            # Use testnet or mainnet
            "ALTER TABLE accounts ADD COLUMN IF NOT EXISTS use_testnet VARCHAR(10) DEFAULT 'true'",

            # Daily trading limits for safety
            "ALTER TABLE accounts ADD COLUMN IF NOT EXISTS daily_trade_limit INTEGER DEFAULT 100",
            "ALTER TABLE accounts ADD COLUMN IF NOT EXISTS daily_loss_limit DECIMAL(18, 2) DEFAULT 1000.00",
        ]

        for migration in migrations:
            try:
                db.execute(text(migration))
                print(f"✓ {migration.split('ADD COLUMN')[1].split()[2]}")
            except Exception as e:
                if "duplicate column" in str(e).lower() or "already exists" in str(e).lower():
                    print(f"⊘ Column already exists, skipping")
                else:
                    print(f"✗ Error: {e}")

        db.commit()
        print("\n✅ Migration completed successfully!")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Migration failed: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    migrate()
