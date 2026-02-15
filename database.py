import os
from supabase import create_client, Client
from datetime import datetime

# Fetch secrets from environment variables
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

def check_user_status(user_id: int):
    """Checks if user exists and their subscription status."""
    try:
        # Check 'users' table for the Telegram user_id
        response = supabase.table("users").select("*").eq("telegram_id", user_id).execute()
        
        if not response.data:
            # New user logic: Register them with a 3-day trial
            # In a real app, you'd perform a supabase.table("users").insert(...) here
            return "new_user"
        
        user_data = response.data[0]
        expiry_str = user_data.get("expiry_date") # Format: '2026-03-01'
        
        if expiry_str:
            expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d")
            if datetime.now() < expiry_date:
                return "premium" if user_data.get("is_premium") else "trial"
        
        return "expired"
    except Exception as e:
        print(f"Database Error: {e}")
        return "error"
