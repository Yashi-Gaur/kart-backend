import os
from supabase import create_client, Client
from typing import Optional

class SupabaseService:
    """
    Supabase client wrapper for database operations.
    
    Handles:
    - Database CRUD operations
    - Authentication token validation
    - Row-level security enforcement
    """
    
    _instance: Optional['SupabaseService'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        url = os.getenv("SUPABASE_URL")
        # Use service_role key for backend (bypasses RLS)
        key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in .env")
        
        self.client: Client = create_client(url, key)
        self._initialized = True
        print("✅ Supabase client initialized")
    
    def get_client(self) -> Client:
        """Get the Supabase client instance"""
        return self.client
    
    # User operations
    async def get_or_create_user(self, email: str, auth_provider: str, profile_name: str = None, user_id: str = None) -> dict:
        """
        Get existing user or create new one.
        Called after successful OAuth authentication.
        
        Args:
            email: User's email from OAuth
            auth_provider: 'google' or 'apple'
            profile_name: Display name (optional)
            user_id: Supabase Auth user ID (optional, for matching)
        """
        
        # Check if user exists by email
        response = self.client.table('users').select('*').eq('email', email).execute()
        
        if response.data and len(response.data) > 0:
            # User exists, update last_login
            user = response.data[0]
            self.client.table('users').update({
                'last_login': 'now()'
            }).eq('id', user['id']).execute()
            
            print(f"✅ Existing user logged in: {email}")
            return user
        
        # Create new user
        # Use the Supabase Auth user_id if provided, otherwise generate new UUID
        new_user = {
            'email': email,
            'auth_provider': auth_provider,
            'profile_name': profile_name or email.split('@')[0]
        }
        
        if user_id:
            new_user['id'] = user_id  # Use Supabase Auth ID
        
        response = self.client.table('users').insert(new_user).execute()
        user = response.data[0]
        
        print(f"✅ New user created: {email}")
        return user
    
    # Location operations
    async def get_user_locations(self, user_id: str) -> list:
        """Get all locations for a user"""
        response = self.client.table('locations').select('*').eq('user_id', user_id).execute()
        return response.data
    
    async def create_location(self, user_id: str, location_data: dict) -> dict:
        """Create a new location for user"""
        
        # If this is being set as default, unset other defaults first
        if location_data.get('is_default'):
            self.client.table('locations').update({
                'is_default': False
            }).eq('user_id', user_id).execute()
        
        location_data['user_id'] = user_id
        response = self.client.table('locations').insert(location_data).execute()
        
        print(f"✅ Location created for user {user_id}")
        return response.data[0]
    
    async def update_location(self, location_id: str, user_id: str, location_data: dict) -> dict:
        """Update existing location"""
        
        # If setting as default, unset other defaults
        if location_data.get('is_default'):
            self.client.table('locations').update({
                'is_default': False
            }).eq('user_id', user_id).execute()
        
        response = self.client.table('locations').update(
            location_data
        ).eq('id', location_id).eq('user_id', user_id).execute()
        
        return response.data[0] if response.data else None
    
    async def delete_location(self, location_id: str, user_id: str) -> bool:
        """Delete a location"""
        response = self.client.table('locations').delete().eq(
            'id', location_id
        ).eq('user_id', user_id).execute()
        
        return len(response.data) > 0
    
    # Search history operations
    async def save_search_history(
        self, 
        user_id: str, 
        raw_input: str, 
        parsed_items: list,
        location_id: str = None,
        location_snapshot: dict = None,
        result_count: int = 0,
        platforms_searched: list = None
    ) -> dict:
        """Save a search to history"""
        
        history_data = {
            'user_id': user_id,
            'raw_input': raw_input,
            'parsed_items': parsed_items,
            'location_id': location_id,
            'location_snapshot': location_snapshot,
            'result_count': result_count,
            'platforms_searched': platforms_searched or []
        }
        
        response = self.client.table('search_history').insert(history_data).execute()
        print(f"✅ Search saved to history for user {user_id}")
        return response.data[0]
    
    async def get_search_history(self, user_id: str, limit: int = 20) -> list:
        """Get user's search history"""
        response = self.client.table('search_history').select(
            '*'
        ).eq('user_id', user_id).order(
            'created_at', desc=True
        ).limit(limit).execute()
        
        return response.data
    
    async def delete_search_history(self, history_id: str, user_id: str) -> bool:
        """Delete a search from history"""
        response = self.client.table('search_history').delete().eq(
            'id', history_id
        ).eq('user_id', user_id).execute()
        
        return len(response.data) > 0
    
    # Shopping list operations
    async def create_shopping_list(
        self, 
        user_id: str, 
        name: str, 
        raw_input: str, 
        parsed_items: list,
        delivery_location_id: str = None,
        is_favorite: bool = False
    ) -> dict:
        """Save a shopping list"""
        
        list_data = {
            'user_id': user_id,
            'name': name,
            'raw_input': raw_input,
            'parsed_items': parsed_items,
            'delivery_location_id': delivery_location_id,
            'is_favorite': is_favorite
        }
        
        response = self.client.table('shopping_lists').insert(list_data).execute()
        print(f"✅ Shopping list '{name}' created for user {user_id}")
        return response.data[0]
    
    async def get_shopping_lists(self, user_id: str) -> list:
        """Get all shopping lists for user"""
        response = self.client.table('shopping_lists').select(
            '*'
        ).eq('user_id', user_id).order(
            'created_at', desc=True
        ).execute()
        
        return response.data
    
    async def update_shopping_list(
        self, 
        list_id: str, 
        user_id: str, 
        update_data: dict
    ) -> dict:
        """Update a shopping list"""
        
        update_data['updated_at'] = 'now()'
        
        response = self.client.table('shopping_lists').update(
            update_data
        ).eq('id', list_id).eq('user_id', user_id).execute()
        
        return response.data[0] if response.data else None
    
    async def delete_shopping_list(self, list_id: str, user_id: str) -> bool:
        """Delete a shopping list"""
        response = self.client.table('shopping_lists').delete().eq(
            'id', list_id
        ).eq('user_id', user_id).execute()
        
        return len(response.data) > 0


# Singleton instance
supabase_service = SupabaseService()