from typing import List, Dict
import re

class AIParser:
    """
    Mock AI parser for development without API costs.
    Uses simple keyword matching instead of Claude API.
    
    TODO: Replace with real Claude API when ready to add credits.
    """
    
    def __init__(self):
        print("⚠️  Using MOCK AI parser (no API costs)")
        print("💡 Add Anthropic credits later to use real Claude AI")
    
    async def parse_shopping_list(self, list_text: str) -> List[Dict]:
        """
        Parse shopping list using simple keyword matching.
        Good enough for development and testing.
        """
        
        # Split by comma or newline
        items_raw = re.split(r'[,\n]+', list_text)
        items_raw = [item.strip() for item in items_raw if item.strip()]
        
        parsed = []
        
        for item in items_raw:
            item_lower = item.lower()
            
            # Extract quantity if present (e.g., "2kg potatoes" or "3 apples")
            quantity = 1
            unit = None
            
            # Try to find quantity patterns
            qty_match = re.search(r'(\d+)\s*(kg|g|l|ml|piece|pieces)?', item_lower)
            if qty_match:
                quantity = int(qty_match.group(1))
                unit = qty_match.group(2) if qty_match.group(2) else None
                # Remove quantity from name
                item = re.sub(r'\d+\s*(kg|g|l|ml|piece|pieces)?', '', item, count=1).strip()
            
            # Categorize by keywords
            if any(word in item_lower for word in [
                'potato', 'tomato', 'onion', 'garlic', 'ginger',
                'milk', 'bread', 'egg', 'rice', 'dal', 'atta', 'flour',
                'oil', 'butter', 'cheese', 'yogurt', 'curd',
                'apple', 'banana', 'mango', 'orange', 'fruit',
                'vegetable', 'veggie', 'grocery', 'food'
            ]):
                category = "grocery"
                platforms = ["blinkit", "zepto", "swiggy_instamart", "bigbasket"]
            
            elif any(word in item_lower for word in [
                'ps5', 'ps4', 'xbox', 'playstation', 'controller',
                'laptop', 'phone', 'iphone', 'samsung', 'macbook',
                'headphone', 'earphone', 'airpods', 'speaker',
                'tv', 'television', 'monitor', 'keyboard', 'mouse',
                'camera', 'tablet', 'ipad', 'electronics', 'gadget'
            ]):
                category = "electronics"
                platforms = ["amazon", "flipkart", "croma"]
            
            elif any(word in item_lower for word in [
                'sofa', 'couch', 'chair', 'table', 'desk',
                'bed', 'mattress', 'wardrobe', 'cabinet',
                'bean bag', 'beanbag', 'shelf', 'bookshelf',
                'furniture', 'home', 'decor'
            ]):
                category = "furniture"
                platforms = ["amazon", "flipkart", "pepperfry", "urban_ladder"]
            
            elif any(word in item_lower for word in [
                'shirt', 'tshirt', 't-shirt', 'jeans', 'pants',
                'dress', 'skirt', 'jacket', 'shoes', 'sneakers',
                'clothes', 'clothing', 'fashion', 'wear'
            ]):
                category = "fashion"
                platforms = ["amazon", "flipkart", "myntra", "ajio"]
            
            else:
                category = "other"
                platforms = ["amazon", "flipkart"]
            
            parsed.append({
                "name": item.strip(),
                "category": category,
                "quantity": quantity,
                "unit": unit,
                "platforms": platforms
            })
        
        return parsed