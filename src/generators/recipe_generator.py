"""Recipe generator for Hebrew keto recipes with RTL support."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

from ..config import get_config
from ..utils.hebrew_utils import HebrewTextProcessor
from ..utils.validation import RecipeData, validate_recipe_data


class RecipeGenerator:
    """Generator for Hebrew keto recipe JSON files."""
    
    def __init__(self):
        """Initialize the recipe generator."""
        self.config = get_config()
        self.hebrew_processor = HebrewTextProcessor()
        self.output_dir = self.config.assets_recipes_path
        
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def create_recipe(
        self,
        name: str,
        category: str,
        prep_time: str,
        ingredients: Union[str, List[str]],
        instructions: Union[str, List[str]],
        nutrition: Dict[str, float],
        kosher: str = "",
        tags: Optional[List[str]] = None,
        diet_options: Optional[List[str]] = None,
        image: Optional[str] = None,
        is_premium: bool = False,
        recipe_id: Optional[str] = None
    ) -> RecipeData:
        """Create a new recipe with Hebrew content support."""
        
        # Generate ID if not provided
        if not recipe_id:
            recipe_id = str(uuid.uuid4())
        
        # Default values
        if tags is None:
            tags = []
        if diet_options is None:
            diet_options = ['ketogenic']
        
        # Create recipe dictionary
        recipe_dict = {
            "id": recipe_id,
            "name": name,
            "category": category,
            "prep_time": prep_time,
            "ingredients": ingredients,
            "instructions": instructions,
            "nutrition": nutrition,
            "kosher": kosher,
            "tags": tags,
            "diet_options": diet_options,
            "image": image,
            "is_premium": is_premium,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "language": self.config.default_recipe_language,
            "text_direction": self.config.default_text_direction,
        }
        
        # Process Hebrew text
        recipe_dict = self.hebrew_processor.format_recipe_text(recipe_dict)
        
        # Validate recipe data
        recipe_data = validate_recipe_data(recipe_dict)
        
        return recipe_data
    
    def save_recipe(self, recipe_data: RecipeData, filename: Optional[str] = None) -> Path:
        """Save recipe to JSON file."""
        if not filename:
            filename = f"recipe_{recipe_data.id}.json"
        
        file_path = self.output_dir / filename
        
        # Convert to dictionary for JSON serialization
        recipe_dict = recipe_data.dict()
        
        # Convert datetime objects to ISO format
        for key, value in recipe_dict.items():
            if isinstance(value, datetime):
                recipe_dict[key] = value.isoformat()
        
        # Save with proper UTF-8 encoding for Hebrew content
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(
                recipe_dict, 
                f, 
                ensure_ascii=False, 
                indent=2,
                separators=(',', ': ')
            )
        
        return file_path
    
    def load_recipe(self, file_path: Union[str, Path]) -> RecipeData:
        """Load recipe from JSON file."""
        file_path = Path(file_path)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            recipe_dict = json.load(f)
        
        # Convert ISO datetime strings back to datetime objects
        for key in ['created_at', 'updated_at']:
            if key in recipe_dict and isinstance(recipe_dict[key], str):
                recipe_dict[key] = datetime.fromisoformat(recipe_dict[key])
        
        return validate_recipe_data(recipe_dict)
    
    def create_sample_recipes(self) -> List[RecipeData]:
        """Create sample Hebrew keto recipes."""
        
        samples = [
            {
                "name": "סלמון קטוגני בתנור",
                "category": "דגים",
                "prep_time": "30 דקות",
                "ingredients": [
                    "500 גרם פילה סלמון",
                    "2 כפות שמן זית",
                    "1 כף רוזמרין קצוץ",
                    "2 שיני שום כתושות",
                    "מלח ופלפל לפי הטעם",
                    "עגבניות שרי לקישוט"
                ],
                "instructions": [
                    "חממו תנור ל-200 מעלות",
                    "שטפו ויבשו את הסלמון",
                    "מרחו שמן זית על הדג",
                    "פזרו רוזמרין ושום",
                    "אפו 15-20 דקות",
                    "הגישו חם עם ירקות"
                ],
                "nutrition": {
                    "carbs": 3.2,
                    "protein": 35.6,
                    "fat": 18.4,
                    "calories": 298
                },
                "kosher": "פרווה",
                "tags": ["קל להכנה", "עשיר בחלבון", "ארוחת ערב"],
                "diet_options": ["ketogenic", "gluten-free"]
            },
            {
                "name": "קציצות בקר בבטן מלאה",
                "category": "בשר",
                "prep_time": "45 דקות",
                "ingredients": [
                    "600 גרם בשר בקר טחון",
                    "1 ביצה",
                    "50 גרם פרמזן מגורד",
                    "2 כפות פטרוזיליה קצוצה",
                    "1 כף שמן אבוקדו",
                    "מלח ופלפל שחור"
                ],
                "instructions": [
                    "ערבבו את כל החומרים בקערה",
                    "צרו כדורים בגודל אגוז מלך",
                    "חממו שמן במחבת",
                    "טגנו 3-4 דקות מכל צד",
                    "בדקו שהבישול מלא",
                    "הגישו עם סלט ירוק"
                ],
                "nutrition": {
                    "carbs": 2.1,
                    "protein": 28.3,
                    "fat": 22.7,
                    "calories": 342
                },
                "kosher": "בשרי",
                "tags": ["מזין", "משפחתי", "ארוחת צהריים"],
                "diet_options": ["ketogenic", "gluten-free"]
            },
            {
                "name": "חביתה בגבינה וירוקים",
                "category": "ביצים",
                "prep_time": "15 דקות",
                "ingredients": [
                    "4 ביצים",
                    "100 גרם גבינת עיזים",
                    "1 כוס תרד טרי",
                    "2 כפות חמאה",
                    "1/4 כוס קשיו קלוי",
                    "מלח ופלפל לפי הטעם"
                ],
                "instructions": [
                    "הקציפו ביצים במזלג",
                    "חממו חמאה במחבת",
                    "הוסיפו תרד ובשלו דקה",
                    "יצקו ביצים למחבת",
                    "הוסיפו גבינה וקשיו",
                    "קפלו לחצי והגישו"
                ],
                "nutrition": {
                    "carbs": 4.8,
                    "protein": 18.2,
                    "fat": 24.1,
                    "calories": 289
                },
                "kosher": "חלבי",
                "tags": ["מהיר", "ארוחת בוקר", "ירקות"],
                "diet_options": ["ketogenic", "vegetarian"]
            }
        ]
        
        recipes = []
        for sample in samples:
            recipe = self.create_recipe(**sample)
            recipes.append(recipe)
        
        return recipes
    
    def generate_recipe_index(self, recipes: List[RecipeData]) -> Dict[str, Any]:
        """Generate an index file for all recipes."""
        index = {
            "version": "1.0",
            "generated_at": datetime.now().isoformat(),
            "total_recipes": len(recipes),
            "language": self.config.default_recipe_language,
            "text_direction": self.config.default_text_direction,
            "categories": {},
            "recipes": []
        }
        
        # Group by categories
        for recipe in recipes:
            category = recipe.category
            if category not in index["categories"]:
                index["categories"][category] = {
                    "name": category,
                    "count": 0,
                    "recipes": []
                }
            
            index["categories"][category]["count"] += 1
            index["categories"][category]["recipes"].append({
                "id": recipe.id,
                "name": recipe.name,
                "prep_time": recipe.prep_time,
                "is_premium": recipe.is_premium,
                "nutrition": recipe.nutrition.dict()
            })
            
            # Add to main recipes list
            index["recipes"].append({
                "id": recipe.id,
                "name": recipe.name,
                "category": recipe.category,
                "prep_time": recipe.prep_time,
                "tags": recipe.tags,
                "diet_options": recipe.diet_options,
                "is_premium": recipe.is_premium,
                "created_at": recipe.created_at.isoformat(),
                "nutrition": recipe.nutrition.dict()
            })
        
        return index
    
    def save_recipe_index(self, index: Dict[str, Any], filename: str = "recipes_index.json") -> Path:
        """Save recipe index to file."""
        file_path = self.output_dir / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(
                index, 
                f, 
                ensure_ascii=False, 
                indent=2,
                separators=(',', ': ')
            )
        
        return file_path
    
    def generate_all_sample_assets(self) -> Dict[str, Any]:
        """Generate all sample recipe assets."""
        # Create sample recipes
        recipes = self.create_sample_recipes()
        
        # Save individual recipe files
        saved_files = []
        for recipe in recipes:
            file_path = self.save_recipe(recipe)
            saved_files.append(str(file_path))
        
        # Generate and save index
        index = self.generate_recipe_index(recipes)
        index_path = self.save_recipe_index(index)
        
        return {
            "success": True,
            "recipes_generated": len(recipes),
            "files_created": saved_files + [str(index_path)],
            "index_file": str(index_path),
            "categories": list(index["categories"].keys())
        }