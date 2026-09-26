from typing import Optional
from app.core.config import settings

supabase = None

if settings.SUPABASE_URL and settings.SUPABASE_SERVICE_KEY:
    try:
        from supabase import create_client, Client
        supabase: Optional[Client] = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_KEY
        )
    except Exception as e:
        print(f"Warning: Failed to initialize Supabase client: {e}. Falling back to local storage.")
        supabase = None