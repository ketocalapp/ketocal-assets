"""Tests for asset generators."""

import pytest
import tempfile
from pathlib import Path

from src.generators import RecipeGenerator, IconGenerator
from src.utils.hebrew_utils import HebrewTextProcessor


class TestRecipeGenerator:
    """Test recipe generation functionality."""
    
    def test_create_recipe(self):
        """Test creating a basic recipe."""
        generator = RecipeGenerator()
        
        recipe = generator.create_recipe(
            name="בדיקת מתכון",
            category="בדיקה",
            prep_time="15 דקות",
            ingredients=["מרכיב 1", "מרכיב 2"],
            instructions=["שלב 1", "שלב 2"],
            nutrition={"carbs": 5.0, "protein": 20.0, "fat": 15.0, "calories": 250}
        )
        
        assert recipe.name == "בדיקת מתכון"
        assert recipe.category == "בדיקה"
        assert recipe.language == "he"
        assert recipe.text_direction == "rtl"
        assert recipe.nutrition.carbs == 5.0
        assert "ketogenic" in recipe.diet_options
    
    def test_save_and_load_recipe(self):
        """Test saving and loading recipe files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            generator = RecipeGenerator()
            generator.output_dir = Path(temp_dir)
            
            recipe = generator.create_recipe(
                name="מתכון לבדיקה",
                category="בדיקה", 
                prep_time="20 דקות",
                ingredients=["רכיב"],
                instructions=["הוראה"],
                nutrition={"carbs": 3.0, "protein": 25.0, "fat": 18.0, "calories": 280}
            )
            
            # Save recipe
            file_path = generator.save_recipe(recipe)
            assert file_path.exists()
            
            # Load recipe
            loaded_recipe = generator.load_recipe(file_path)
            assert loaded_recipe.name == recipe.name
            assert loaded_recipe.nutrition.carbs == recipe.nutrition.carbs


class TestIconGenerator:
    """Test icon generation functionality."""
    
    def test_create_category_icon(self):
        """Test creating category icons."""
        with tempfile.TemporaryDirectory() as temp_dir:
            generator = IconGenerator()
            generator.output_dir = Path(temp_dir)
            
            results = generator.create_category_icon(
                "test_category",
                "T",
                sizes=[24, 48]
            )
            
            assert len(results["success"]) == 2
            assert len(results["failed"]) == 0
            
            # Check files exist
            for icon_path in results["success"]:
                assert icon_path.exists()
                assert icon_path.suffix == ".png"


class TestHebrewTextProcessor:
    """Test Hebrew text processing."""
    
    def test_is_hebrew_text(self):
        """Test Hebrew text detection."""
        processor = HebrewTextProcessor()
        
        assert processor.is_hebrew_text("שלום עולם")
        assert processor.is_hebrew_text("Hello שלום")
        assert not processor.is_hebrew_text("Hello World")
        assert not processor.is_hebrew_text("123")
    
    def test_normalize_hebrew_text(self):
        """Test Hebrew text normalization."""
        processor = HebrewTextProcessor()
        
        text = "שלום עולם"
        normalized = processor.normalize_hebrew_text(text)
        
        # Should return the same text for well-formed Hebrew
        assert normalized == text
    
    def test_format_recipe_text(self):
        """Test recipe text formatting."""
        processor = HebrewTextProcessor()
        
        recipe_data = {
            "name": "מתכון בדיקה",
            "category": "בדיקה",
            "ingredients": ["רכיב 1", "רכיב 2"],
            "instructions": "הוראות הכנה"
        }
        
        formatted = processor.format_recipe_text(recipe_data)
        
        assert formatted["language"] == "he"
        assert formatted["text_direction"] == "rtl"
        assert "name" in formatted
        assert "category" in formatted
    
    def test_validate_hebrew_content(self):
        """Test Hebrew content validation."""
        processor = HebrewTextProcessor()
        
        # Good Hebrew text
        issues = processor.validate_hebrew_content("שלום עולם")
        assert len(issues) == 0
        
        # Text with potential issues
        issues = processor.validate_hebrew_content("Hello")  # No Hebrew
        # Should not fail for non-Hebrew text, just note it