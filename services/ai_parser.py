import os
import json
from anthropic import Anthropic
from typing import List, Dict

class AIParser:
    """
    Uses Claude to parse natural language shopping lists into structured data.
    
    Example:
        Input: "2kg potatoes, PS5 controller, bean bag"
        Output: [
            {"name": "potatoes", "category": "grocery", "quantity": 2, "unit": "kg", "platforms": ["blinkit", "zepto"]},
            {"name": "PS5 controller", "category": "electronics", "quantity": 1, "platforms": ["amazon", "flipkart"]},
            {"name": "bean bag", "category": "furniture", "quantity": 1, "platforms": ["amazon", "pepperfry"]}
        ]
    """
    
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        self.client = Anthropic(api_key=api_key)
    
    async def parse_shopping_list(self, list_text: str) -> List[Dict]:
        """
        Parse shopping list using Claude API.
        
        Why async? Because we'll later call multiple APIs in parallel.
        Claude API call is I/O bound, so async allows other work while waiting.
        """
        
        # Prompt engineering: be very specific about what we want
        prompt = f"""Parse this shopping list into structured JSON. For each item, determine:
            1. name (cleaned product name)
            2. category (grocery/electronics/furniture/clothing/other)
            3. quantity (number, default 1)
            4. unit (kg/L/piece/null)
            5. platforms (array of best Indian shopping platforms for this category)

            Platform mapping guide:
            - grocery/daily essentials → ["blinkit", "zepto", "swiggy_instamart", "bigbasket"]
            - electronics/gadgets → ["amazon", "flipkart", "croma"]
            - furniture/home → ["amazon", "flipkart", "pepperfry", "urban_ladder"]
            - fashion/clothing → ["amazon", "flipkart", "myntra", "ajio"]
            - books/media → ["amazon", "flipkart"]

            Shopping list: "{list_text}"

            Return ONLY a JSON array, no markdown, no explanation. Format:
            [
            {{"name": "...", "category": "...", "quantity": 1, "unit": "...", "platforms": ["..."]}},
            ...
            ]"""

        try:
            # Call Claude API
            # We use claude-sonnet-4-20250514 (fast, cheap, good for structured tasks)
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Extract text response
            response_text = message.content[0].text
            
            # Parse JSON (Claude should return valid JSON based on our prompt)
            parsed_items = json.loads(response_text)
            
            return parsed_items
            
        except json.JSONDecodeError as e:
            # If Claude returns invalid JSON, log it and raise
            print(f"Failed to parse Claude response as JSON: {response_text}")
            raise ValueError(f"AI returned invalid JSON: {e}")
        except Exception as e:
            # Catch any other API errors
            print(f"AI parsing error: {e}")
            raise