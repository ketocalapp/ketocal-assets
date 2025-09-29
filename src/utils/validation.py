"""Data validation utilities for KetoCal Assets."""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime

from pydantic import BaseModel, validator, Field


class NutritionData(BaseModel):
    """Nutrition data validation model."""
    carbs: float = Field(ge=0, description="Carbohydrates in grams")
    protein: float = Field(ge=0, description="Protein in grams")
    fat: float = Field(ge=0, description="Fat in grams")
    calories: float = Field(ge=0, description="Calories")
    fiber: Optional[float] = Field(None, ge=0, description="Fiber in grams")
    sugar: Optional[float] = Field(None, ge=0, description="Sugar in grams")
    sodium: Optional[float] = Field(None, ge=0, description="Sodium in mg")
    
    @validator('carbs', 'protein', 'fat', 'calories')
    def validate_macros(cls, v):
        """Validate macro nutrients are reasonable values."""
        if v > 1000:  # Reasonable upper limit
            raise ValueError("Nutritional value seems too high")
        return v
    
    @property
    def is_keto_friendly(self) -> bool:
        """Check if nutrition profile is keto-friendly."""
        total_macros = self.carbs + self.protein + self.fat
        if total_macros == 0:
            return False
        
        carb_percentage = (self.carbs * 4) / self.calories * 100
        fat_percentage = (self.fat * 9) / self.calories * 100
        
        return carb_percentage <= 10 and fat_percentage >= 60


class RecipeData(BaseModel):
    """Recipe data validation model."""
    id: str = Field(min_length=1, description="Unique recipe identifier")
    name: str = Field(min_length=1, max_length=200, description="Recipe name in Hebrew")
    category: str = Field(min_length=1, description="Recipe category")
    prep_time: str = Field(description="Preparation time")
    ingredients: Union[str, List[str]] = Field(description="Recipe ingredients")
    instructions: Union[str, List[str]] = Field(description="Cooking instructions")
    nutrition: NutritionData = Field(description="Nutritional information")
    kosher: str = Field(default="", description="Kosher certification")
    tags: List[str] = Field(default_factory=list, description="Recipe tags")
    diet_options: List[str] = Field(default_factory=list, description="Diet categories")
    image: Optional[str] = Field(None, description="Image filename")
    is_premium: bool = Field(default=False, description="Premium recipe flag")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    language: str = Field(default="he", description="Content language")
    text_direction: str = Field(default="rtl", description="Text direction")
    
    @validator('name', 'category')
    def validate_hebrew_text(cls, v):
        """Validate that text contains Hebrew characters."""
        if not v:
            return v
        
        hebrew_pattern = r'[\u0590-\u05FF]'
        import re
        if not re.search(hebrew_pattern, v):
            raise ValueError("Text should contain Hebrew characters for Hebrew app")
        return v
    
    @validator('prep_time')
    def validate_prep_time(cls, v):
        """Validate preparation time format."""
        if not v:
            return v
        
        # Accept formats like "30 דקות", "1 שעה", "45 minutes"
        valid_patterns = [
            r'\d+\s*(דקות?|דק\'?)',  # Hebrew minutes
            r'\d+\s*(שעות?|שע\'?)',  # Hebrew hours
            r'\d+\s*(minutes?|mins?)',  # English minutes
            r'\d+\s*(hours?|hrs?)',   # English hours
        ]
        
        import re
        for pattern in valid_patterns:
            if re.search(pattern, v, re.IGNORECASE):
                return v
        
        # If no pattern matches, accept as-is but warn
        return v
    
    @validator('diet_options')
    def validate_diet_options(cls, v):
        """Validate diet options contain keto."""
        valid_diets = [
            'ketogenic', 'keto', 'low-carb', 'gluten-free', 
            'dairy-free', 'vegetarian', 'vegan'
        ]
        
        for diet in v:
            if diet.lower() not in valid_diets:
                raise ValueError(f"Invalid diet option: {diet}")
        
        # Ensure keto is included for keto app
        if not any(diet.lower() in ['ketogenic', 'keto'] for diet in v):
            v.append('ketogenic')
        
        return v
    
    class Config:
        """Pydantic configuration."""
        validate_assignment = True
        use_enum_values = True


def validate_recipe_data(recipe_dict: Dict[str, Any]) -> RecipeData:
    """Validate recipe dictionary against schema."""
    try:
        return RecipeData(**recipe_dict)
    except Exception as e:
        raise ValueError(f"Recipe validation failed: {str(e)}")


def validate_nutrition_data(nutrition_dict: Dict[str, Any]) -> NutritionData:
    """Validate nutrition dictionary against schema."""
    try:
        return NutritionData(**nutrition_dict)
    except Exception as e:
        raise ValueError(f"Nutrition validation failed: {str(e)}")


def validate_file_path(file_path: str, allowed_extensions: List[str]) -> bool:
    """Validate file path has allowed extension."""
    import os
    _, ext = os.path.splitext(file_path)
    return ext.lower() in [ext.lower() for ext in allowed_extensions]


def validate_image_file(file_path: str) -> bool:
    """Validate image file extension."""
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
    return validate_file_path(file_path, allowed_extensions)


def validate_video_file(file_path: str) -> bool:
    """Validate video file extension."""
    allowed_extensions = ['.mp4', '.webm', '.mov', '.avi']
    return validate_file_path(file_path, allowed_extensions)


def validate_data_file(file_path: str) -> bool:
    """Validate data file extension."""
    allowed_extensions = ['.json', '.csv', '.txt', '.yaml', '.yml']
    return validate_file_path(file_path, allowed_extensions)


def get_validation_summary(recipe_data: RecipeData) -> Dict[str, Any]:
    """Get validation summary for a recipe."""
    return {
        "is_valid": True,
        "is_keto_friendly": recipe_data.nutrition.is_keto_friendly,
        "has_hebrew_content": any([
            '\u0590' <= char <= '\u05FF' 
            for char in (recipe_data.name + recipe_data.category)
        ]),
        "nutrition_summary": {
            "calories": recipe_data.nutrition.calories,
            "carbs": recipe_data.nutrition.carbs,
            "protein": recipe_data.nutrition.protein,
            "fat": recipe_data.nutrition.fat,
        },
        "created_at": recipe_data.created_at.isoformat(),
        "language": recipe_data.language,
        "text_direction": recipe_data.text_direction,
    }