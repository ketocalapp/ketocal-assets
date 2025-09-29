"""Hebrew text processing utilities with RTL support."""

import re
import unicodedata
from typing import List, Optional, Dict, Any

from arabic_reshaper import arabic_reshaper
from bidi.algorithm import get_display


class HebrewTextProcessor:
    """Processor for Hebrew text with RTL support and proper formatting."""
    
    def __init__(self):
        """Initialize the Hebrew text processor."""
        self.hebrew_pattern = re.compile(r'[\u0590-\u05FF]+')
        self.rtl_mark = '\u200F'  # Right-to-left mark
        self.ltr_mark = '\u200E'  # Left-to-right mark
        
    def is_hebrew_text(self, text: str) -> bool:
        """Check if text contains Hebrew characters."""
        return bool(self.hebrew_pattern.search(text))
    
    def normalize_hebrew_text(self, text: str) -> str:
        """Normalize Hebrew text using Unicode normalization."""
        # Normalize to NFD (decomposed form) then to NFC (composed form)
        normalized = unicodedata.normalize('NFD', text)
        normalized = unicodedata.normalize('NFC', normalized)
        return normalized
    
    def add_rtl_marks(self, text: str) -> str:
        """Add RTL marks to Hebrew text for proper display."""
        if not self.is_hebrew_text(text):
            return text
        
        # Add RTL mark at the beginning if it's Hebrew text
        if not text.startswith(self.rtl_mark):
            text = self.rtl_mark + text
        
        return text
    
    def format_mixed_text(self, text: str) -> str:
        """Format text that contains both Hebrew and Latin characters."""
        # Split text into segments and identify Hebrew vs Latin
        segments = []
        current_segment = ""
        current_is_hebrew = None
        
        for char in text:
            char_is_hebrew = bool(self.hebrew_pattern.match(char))
            
            if current_is_hebrew is None:
                current_is_hebrew = char_is_hebrew
                current_segment = char
            elif current_is_hebrew == char_is_hebrew:
                current_segment += char
            else:
                # Direction changed, save current segment and start new one
                if current_is_hebrew:
                    segments.append(self.rtl_mark + current_segment)
                else:
                    segments.append(self.ltr_mark + current_segment)
                
                current_segment = char
                current_is_hebrew = char_is_hebrew
        
        # Add the last segment
        if current_segment:
            if current_is_hebrew:
                segments.append(self.rtl_mark + current_segment)
            else:
                segments.append(self.ltr_mark + current_segment)
        
        return "".join(segments)
    
    def prepare_for_display(self, text: str) -> str:
        """Prepare Hebrew text for proper RTL display."""
        # Normalize the text first
        text = self.normalize_hebrew_text(text)
        
        # Add RTL marks for proper direction
        text = self.add_rtl_marks(text)
        
        # Use bidi algorithm for proper display
        display_text = get_display(text)
        
        return display_text
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize Hebrew text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Normalize Hebrew text
        text = self.normalize_hebrew_text(text)
        
        # Remove any existing direction marks and re-add them properly
        text = text.replace(self.rtl_mark, '').replace(self.ltr_mark, '')
        text = self.add_rtl_marks(text)
        
        return text
    
    def format_recipe_text(self, recipe_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format all text fields in a recipe for proper Hebrew display."""
        formatted_recipe = recipe_data.copy()
        
        # Fields that need Hebrew processing
        text_fields = [
            'name', 'category', 'ingredients', 'instructions', 
            'kosher', 'description', 'notes'
        ]
        
        for field in text_fields:
            if field in formatted_recipe and formatted_recipe[field]:
                if isinstance(formatted_recipe[field], str):
                    formatted_recipe[field] = self.clean_text(formatted_recipe[field])
                elif isinstance(formatted_recipe[field], list):
                    formatted_recipe[field] = [
                        self.clean_text(item) if isinstance(item, str) else item
                        for item in formatted_recipe[field]
                    ]
        
        # Special handling for tags (list of strings)
        if 'tags' in formatted_recipe and formatted_recipe['tags']:
            formatted_recipe['tags'] = [
                self.clean_text(tag) for tag in formatted_recipe['tags']
            ]
        
        # Add text direction metadata
        formatted_recipe['text_direction'] = 'rtl'
        formatted_recipe['language'] = 'he'
        
        return formatted_recipe
    
    def validate_hebrew_content(self, text: str) -> List[str]:
        """Validate Hebrew content and return list of issues found."""
        issues = []
        
        if not text:
            return issues
        
        # Check for proper Unicode normalization
        if text != self.normalize_hebrew_text(text):
            issues.append("Text is not properly Unicode normalized")
        
        # Check for mixed direction issues
        if self.is_hebrew_text(text) and not text.startswith(self.rtl_mark):
            issues.append("Hebrew text missing RTL mark")
        
        # Check for common encoding issues
        if '?' in text and self.is_hebrew_text(text):
            issues.append("Possible encoding issues detected")
        
        # Check for improper character combinations
        if re.search(r'[\u0590-\u05FF]\s+[\u0041-\u005A\u0061-\u007A]', text):
            issues.append("Hebrew and Latin characters may need better separation")
        
        return issues


def format_hebrew_text(text: str) -> str:
    """Convenience function to format Hebrew text for display."""
    processor = HebrewTextProcessor()
    return processor.prepare_for_display(text)


def validate_rtl_text(text: str) -> List[str]:
    """Convenience function to validate RTL text."""
    processor = HebrewTextProcessor()
    return processor.validate_hebrew_content(text)


def create_rtl_json_schema() -> Dict[str, Any]:
    """Create a JSON schema template for RTL content."""
    return {
        "language": "he",
        "text_direction": "rtl",
        "encoding": "utf-8",
        "unicode_normalization": "NFC",
        "bidi_support": True
    }