import os
import httpx
from typing import List, Dict, Optional

class SerpSearchService:
    """
    Integrates with SerpAPI to search Google Shopping.
    
    SerpAPI provides structured data from Google Shopping results,
    including prices, images, ratings, and seller info.
    """
    
    def __init__(self):
        self.api_key = os.getenv("SERP_API_KEY")
        if not self.api_key:
            print("⚠️  SERP_API_KEY not found - product search will fail")
        self.base_url = "https://serpapi.com/search"
    
    async def search_product(
        self, 
        query: str, 
        location: str = "India",
        max_results: int = 5
    ) -> List[Dict]:
        """
        Search for a product on Google Shopping.
        
        Args:
            query: Product name (e.g., "potatoes 2kg")
            location: Geographic location for results (default: India)
            max_results: Number of results to return
            
        Returns:
            List of product dictionaries with price, image, rating, etc.
        """
        
        if not self.api_key:
            print(f"⚠️  Skipping SerpAPI search for '{query}' - no API key")
            return []
        
        params = {
            "engine": "google_shopping",
            "q": query,
            "location": location,
            "gl": "in",  # Country: India
            "hl": "en",  # Language: English
            "api_key": self.api_key,
            "num": max_results
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()
            
            # Extract shopping results
            shopping_results = data.get("shopping_results", [])
            
            # Transform to our standard format
            products = []
            for result in shopping_results[:max_results]:
                product = self._transform_serp_result(result, query)
                if product:
                    products.append(product)
            
            print(f"✅ SerpAPI found {len(products)} results for '{query}'")
            return products
            
        except httpx.HTTPStatusError as e:
            print(f"❌ SerpAPI HTTP error for '{query}': {e.response.status_code}")
            return []
        except httpx.RequestError as e:
            print(f"❌ SerpAPI request error for '{query}': {e}")
            return []
        except Exception as e:
            print(f"❌ Unexpected SerpAPI error for '{query}': {e}")
            return []
    
    def _transform_serp_result(self, result: Dict, query: str) -> Optional[Dict]:
        """
        Transform SerpAPI result to our standard product format.
        
        Standard format:
        {
            "name": str,
            "price": float,
            "currency": str,
            "image_url": str,
            "product_url": str,
            "rating": float,
            "reviews_count": int,
            "platform": str,
            "seller": str,
            "delivery_info": str,
            "in_stock": bool
        }
        """
        print(f"🔍 Raw SerpAPI result keys: {result.keys()}")
        print(f"   Link field: {result.get('link', 'MISSING')}")
        try:
            # Extract price
            price_str = result.get("price", "0")
            # Remove currency symbols and commas (e.g., "₹1,234" -> 1234)
            price = float(price_str.replace("₹", "").replace(",", "").strip())
            
            # Extract other fields
            product = {
                "name": result.get("title", query),
                "price": price,
                "currency": "INR",
                "image_url": result.get("thumbnail", ""),
                "product_url": result.get("product_link", ""),
                "rating": float(result.get("rating", 0) or 0),
                "reviews_count": int(result.get("reviews", 0) or 0),
                "platform": self._extract_platform(result.get("source", "Unknown")),
                "seller": result.get("source", "Unknown"),
                "delivery_info": result.get("delivery", "Standard delivery"),
                "in_stock": True  # SerpAPI usually only shows in-stock items
            }
            
            return product
            
        except (ValueError, TypeError) as e:
            print(f"⚠️  Failed to parse SerpAPI result: {e}")
            return None
    
    def _extract_platform(self, source: str) -> str:
        """
        Map seller/source to known platform names.
        
        Examples:
            "Amazon.in" -> "amazon"
            "Flipkart" -> "flipkart"
            "BigBasket" -> "bigbasket"
        """
        
        source_lower = source.lower()
        
        if "amazon" in source_lower:
            return "amazon"
        elif "flipkart" in source_lower:
            return "flipkart"
        elif "bigbasket" in source_lower:
            return "bigbasket"
        elif "blinkit" in source_lower:
            return "blinkit"
        elif "zepto" in source_lower:
            return "zepto"
        elif "swiggy" in source_lower or "instamart" in source_lower:
            return "swiggy_instamart"
        elif "myntra" in source_lower:
            return "myntra"
        elif "ajio" in source_lower:
            return "ajio"
        elif "croma" in source_lower:
            return "croma"
        elif "pepperfry" in source_lower:
            return "pepperfry"
        else:
            return source  # Return as-is if unknown