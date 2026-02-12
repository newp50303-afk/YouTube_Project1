import os
import sys

def reset_database():
    """Reset the database by deleting and recreating it"""
    
    db_path = 'data/database.db'
    
    if os.path.exists(db_path):
        confirm = input(f"⚠️  This will DELETE {db_path} and all data. Continue? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Cancelled.")
            return
        
        try:
            os.remove(db_path)
            print(f"✓ Deleted {db_path}")
        except Exception as e:
            print(f"✗ Error deleting database: {e}")
            return
    
    # Recreate database
    from backend.models.database import init_db
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    init_db(config['database']['path'])
    
    print("✓ Database recreated successfully")
    print("\nDatabase is now empty. Add channels through the web interface.")

if __name__ == '__main__':
    print("=" * 60)
    print("Database Reset Utility")
    print("=" * 60)
    reset_database()
