import asyncio
from typing import List, Dict
from services.serp_search import SerpSearchService

class SearchEngine:
    """
    Orchestrates product search across multiple platforms.
    
    Currently supports:
    - SerpAPI (Google Shopping)
    
    Future: Amazon PA-API, Flipkart Affiliate API
    
    Workflow:
    1. Take parsed items from AI
    2. Search each item on all platforms in parallel
    3. Rank and deduplicate results
    4. Return top products per item
    """
    
    def __init__(self):
        self.serp_service = SerpSearchService()
    
    async def search_items(self, parsed_items: List[Dict]) -> List[Dict]:
        """
        Search for multiple items across all platforms.
        
        Args:
            parsed_items: List of items from AI parser
                [
                    {"name": "potatoes", "quantity": 2, "unit": "kg", ...},
                    {"name": "PS5 controller", ...}
                ]
        
        Returns:
            List of items with product results:
                [
                    {
                        "item": {"name": "potatoes", ...},
                        "products": [
                            {"name": "Fresh Potatoes", "price": 50, ...},
                            ...
                        ]
                    },
                    ...
                ]
        """
        
        print(f"🔍 Searching for {len(parsed_items)} items...")
        
        # Search all items in parallel
        tasks = [
            self._search_single_item(item) 
            for item in parsed_items
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out errors
        valid_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"❌ Error searching item {i}: {result}")
                # Still include the item but with no products
                valid_results.append({
                    "item": parsed_items[i],
                    "products": []
                })
            else:
                valid_results.append(result)
        
        return valid_results
    
    async def _search_single_item(self, item: Dict) -> Dict:
        """
        Search for a single item across all platforms.
        
        Constructs search query from item data, then searches all platforms
        in parallel using asyncio.gather().
        """
        
        # Build search query
        query = self._build_search_query(item)
        
        print(f"🔎 Searching: {query}")
        
        # Search all platforms in parallel
        # Currently only SerpAPI, but structure ready for more
        serp_task = self.serp_service.search_product(query, max_results=5)
        
        # Future: Add Amazon and Flipkart tasks here
        # amazon_task = self.amazon_service.search_product(query)
        # flipkart_task = self.flipkart_service.search_product(query)
        
        results = await asyncio.gather(
            serp_task,
            # amazon_task,
            # flipkart_task,
            return_exceptions=True
        )
        
        # Combine results from all platforms
        all_products = []
        for platform_results in results:
            if isinstance(platform_results, list):
                all_products.extend(platform_results)
            elif isinstance(platform_results, Exception):
                print(f"⚠️  Platform error for '{query}': {platform_results}")
        
        # Rank products
        ranked_products = self._rank_products(all_products, item)
        
        return {
            "item": item,
            "products": ranked_products
        }
    
    def _build_search_query(self, item: Dict) -> str:
        """
        Build optimal search query from parsed item.
        
        Examples:
            {"name": "potatoes", "quantity": 2, "unit": "kg"}
            -> "potatoes 2kg"
            
            {"name": "PS5 controller", "quantity": 1}
            -> "PS5 controller"
        """
        
        query = item["name"]
        
        # Add quantity/unit if relevant for search
        # (e.g., "2kg potatoes" but not "1 PS5 controller")
        quantity = item.get("quantity", 1)
        unit = item.get("unit")
        
        if unit and quantity > 1:
            query = f"{query} {quantity}{unit}"
        
        return query
    
    def _rank_products(self, products: List[Dict], item: Dict) -> List[Dict]:
        """
        Rank and filter products for an item.
        
        Ranking formula (weights):
        - Price (lower is better): 35%
        - Rating (higher is better): 30%
        - Delivery speed: 20%
        - Platform variety: 15%
        
        Returns top 10 products, deduplicated.
        """
        
        if not products:
            return []
        
        print(f"📊 Ranking {len(products)} products for '{item['name']}'")
        
        # Score each product
        scored_products = []
        for product in products:
            score = self._calculate_product_score(product, item)
            scored_products.append({
                **product,
                "score": score
            })
            print(f"  • {product['name'][:50]} | Score: {score:.2f} | URL: {product.get('product_url', 'NO URL')[:50]}")
        
        # Sort by score (higher is better)
        scored_products.sort(key=lambda p: p["score"], reverse=True)
        
        # Deduplicate by URL or name+seller (if URL is empty)
        seen_keys = set()
        unique_products = []
        for product in scored_products:
            url = product.get("product_url", "")
            
            # Create unique key: use URL if present, otherwise use name+seller
            if url:
                unique_key = url
            else:
                unique_key = f"{product['name']}|{product.get('seller', '')}"
            
            if unique_key not in seen_keys:
                seen_keys.add(unique_key)
                unique_products.append(product)
            else:
                print(f"  ⚠️  Skipped duplicate: {unique_key[:80]}")
        
        print(f"✅ After deduplication: {len(unique_products)} unique products")
        
        # Return top 10
        return unique_products[:10]
    
    def _calculate_product_score(self, product: Dict, item: Dict) -> float:
        """
        Calculate ranking score for a product.
        
        Score = price_score * 0.35 + rating_score * 0.30 + 
                delivery_score * 0.20 + platform_score * 0.15
        
        All scores normalized to 0-100 scale.
        """
        
        # Price score (inverse - lower price = higher score)
        # Normalize assuming ₹10,000 as expensive
        price = product.get("price", 0)
        if price > 0:
            price_score = max(0, 100 - (price / 100))  # Rough normalization
        else:
            price_score = 0
        
        # Rating score (0-5 stars -> 0-100)
        rating = product.get("rating", 0)
        rating_score = (rating / 5.0) * 100
        
        # Delivery score (placeholder - SerpAPI doesn't always provide this)
        delivery_info = product.get("delivery_info", "").lower()
        if "today" in delivery_info or "same day" in delivery_info:
            delivery_score = 100
        elif "tomorrow" in delivery_info or "next day" in delivery_info:
            delivery_score = 80
        elif "2 day" in delivery_info or "express" in delivery_info:
            delivery_score = 60
        else:
            delivery_score = 40  # Standard delivery
        
        # Platform score (prefer platforms suggested by AI parser)
        preferred_platforms = item.get("platforms", [])
        product_platform = product.get("platform", "").lower()
        
        if product_platform in [p.lower() for p in preferred_platforms]:
            platform_score = 100
        else:
            platform_score = 50  # Not preferred but still valid
        
        # Weighted average
        total_score = (
            price_score * 0.35 +
            rating_score * 0.30 +
            delivery_score * 0.20 +
            platform_score * 0.15
        )
        
        return total_score