# Asset Structure Guide

Complete guide to organizing and managing assets for the KetoCal Hebrew keto app.

## Overview

The KetoCal assets are organized to support a Hebrew mobile application with proper RTL (right-to-left) text support, keto-friendly recipes, and optimized media content.

## Directory Structure

```
assets/
├── recipes/           # Hebrew recipe data (JSON)
├── images/           # Photos and illustrations  
├── videos/           # Cooking instruction videos
├── icons/            # App icons and UI elements
├── data/             # Structured data (CSV, etc.)
└── sync_manifest.json # Sync metadata
```

## Recipe Assets (`recipes/`)

### File Naming Convention

```
recipe_[uuid].json           # Individual recipes
recipes_index.json           # Master index of all recipes
category_[category_name].json # Category-specific collections
```

### Recipe JSON Structure

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "סלמון קטוגני בתנור",
  "category": "דגים",
  "prep_time": "30 דקות",
  "ingredients": [
    "500 גרם פילה סלמון טרי",
    "2 כפות שמן זית איכותי",
    "1 כף רוזמרין קצוץ",
    "2 שיני שום כתושות",
    "מלח ופלפל שחור לפי הטעם"
  ],
  "instructions": [
    "חממו תנור ל-200 מעלות צלזיוס",
    "שטפו ויבשו את פילה הסלמון",
    "מרחו שמן זית על כל הדג",
    "פזרו רוזמרין ושום על הסלמון",
    "תבלו במלח ופלפל",
    "אפו במשך 15-20 דקות עד שהדג מתפרק בקלות"
  ],
  "nutrition": {
    "carbs": 3.2,
    "protein": 35.6, 
    "fat": 18.4,
    "calories": 298,
    "fiber": 0.5,
    "sugar": 1.2,
    "sodium": 245
  },
  "kosher": "פרווה",
  "tags": ["קל להכנה", "עשיר בחלבון", "ארוחת ערב"],
  "diet_options": ["ketogenic", "gluten-free", "dairy-free"],
  "image": "salmon_keto_oven.jpg",
  "is_premium": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "language": "he",
  "text_direction": "rtl"
}
```

### Recipe Categories (Hebrew)

```
בשר      # Meat dishes
דגים     # Fish and seafood  
ביצים    # Egg-based dishes
ירקות    # Vegetables
חלבי     # Dairy
קינוחים  # Desserts
משקאות   # Beverages
חטיפים   # Snacks
```

### Nutrition Guidelines

For keto compliance:
- **Carbs**: ≤ 10g per serving
- **Fat**: ≥ 15g per serving (60-75% of calories)
- **Protein**: 20-30% of calories
- **Net carbs**: Total carbs - fiber ≤ 5g

## Image Assets (`images/`)

### File Naming Convention

```
[category]_[recipe_name]_[variant].[ext]
salmon_keto_oven_main.jpg       # Main recipe photo
salmon_keto_oven_step1.jpg      # Step-by-step photos
salmon_keto_oven_ingredient.jpg # Ingredient layout
category_fish_icon.png          # Category illustrations
```

### Image Specifications

#### Recipe Photos
- **Resolution**: 1920x1080 max (16:9 aspect ratio preferred)
- **Formats**: WebP (optimized)
- **Quality**: 85% JPEG compression
- **File Size**: < 1MB per image
- **Color Profile**: sRGB

#### Category Images
- **Resolution**: 800x600 max (4:3 aspect ratio)
- **Usage**: Category headers, navigation
- **Style**: Clean, appetizing, consistent lighting

#### Ingredient Photos
- **Resolution**: 600x600 (square format)
- **Background**: White or transparent
- **Usage**: Shopping lists, ingredient identification

### Image Processing Pipeline

1. **Input Validation**: Check format, size, quality
2. **Resize**: Scale to mobile-appropriate dimensions
3. **Optimize**: Compress while maintaining quality
4. **WebP Generation**: Create modern format versions
5. **Thumbnail Creation**: Generate preview versions
6. **Quality Check**: Validate output meets standards

## Video Assets (`videos/`)

### File Naming Convention

```
[recipe_id]_cooking_demo.mp4    # Full cooking demonstration
[recipe_id]_technique_[name].mp4 # Specific techniques
[category]_tips.mp4             # Category cooking tips
```

### Video Specifications

- **Format**: MP4 (H.264 codec)
- **Resolution**: 1080p max, 720p recommended
- **Frame Rate**: 30 FPS
- **Bitrate**: 2-5 Mbps for mobile streaming
- **Audio**: Hebrew narration with clear pronunciation
- **Subtitles**: Hebrew SRT files included
- **Duration**: 2-10 minutes per video

### Video Content Guidelines

#### Cooking Demonstrations
- Clear view of all cooking steps
- Good lighting and stable camera
- Hebrew instructions (spoken and/or text overlay)
- Focus on keto-specific techniques
- Show final plating and presentation

#### Technique Videos
- Close-up shots of specific skills
- Slow motion for complex techniques
- Multiple camera angles when helpful
- Clear audio instruction in Hebrew

## Icon Assets (`icons/`)

### Directory Structure

```
icons/
├── categories/        # Recipe category icons
├── nutrition/         # Macro and nutrition icons  
├── ui/               # Interface elements
├── android/          # Android-specific sizes
├── ios/              # iOS-specific sizes
├── web/              # Web application icons
└── icons_index.json  # Icon catalog
```

### Icon Specifications

#### Standard Sizes
- **24px**: Small UI elements
- **32px**: Menu items
- **48px**: Standard buttons
- **64px**: Large buttons, small cards
- **96px**: Medium cards
- **128px**: Large cards
- **192px**: App launcher (Android)
- **256px**: App launcher (high-res)
- **512px**: App store graphics

#### Design Guidelines
- **Style**: Consistent flat design with subtle shadows
- **Colors**: Match app theme (primary green, secondary orange)
- **Background**: Transparent PNG format
- **Hebrew Support**: RTL-aware layouts where applicable

### Category Icons

Each recipe category has themed icons:

```
בשר    🥩  Red theme (#D32F2F)
דגים   🐟  Blue theme (#1976D2)  
ביצים  🥚  Orange theme (#F57C00)
ירקות  🥬  Green theme (#388E3C)
חלבי   🧀  Yellow theme (#FBC02D)
קינוחים 🍰  Pink theme (#E91E63)
משקאות 🥤  Cyan theme (#00BCD4)
חטיפים 🥜  Brown theme (#795548)
```

## Data Assets (`data/`)

### Nutrition Database (`nutrition_data.csv`)

```csv
food_item_he,food_item_en,carbs_per_100g,protein_per_100g,fat_per_100g,calories_per_100g
אבוקדו,Avocado,8.5,2.0,14.7,160
סלמון,Salmon,0.0,25.4,13.4,208
ביצה,Egg,0.6,12.6,9.5,155
```

### Ingredient Conversions (`conversions.csv`)

```csv
ingredient_he,unit_he,unit_en,grams_per_unit
קמח שקדים,כוס,cup,112
שמן זית,כף,tablespoon,14
חמאה,כף,tablespoon,14
```

### Kosher Classifications (`kosher_guide.json`)

```json
{
  "classifications": {
    "בשרי": {
      "description": "מוצרים המכילים בשר",
      "restrictions": ["לא לערבב עם חלבי"],
      "examples": ["בקר", "עוף", "כבש"]
    },
    "חלבי": {
      "description": "מוצרים המכילים חלב", 
      "restrictions": ["לא לערבב עם בשרי"],
      "examples": ["גבינה", "יוגורט", "חמאה"]
    },
    "פרווה": {
      "description": "לא בשרי ולא חלבי",
      "restrictions": [],
      "examples": ["דגים", "ירקות", "פירות"]
    }
  }
}
```

## Quality Standards

### Hebrew Content

#### Text Requirements
- **Encoding**: UTF-8 with BOM
- **Direction**: RTL markers included
- **Typography**: Proper Hebrew punctuation
- **Spelling**: Modern Hebrew spelling standards
- **Grammar**: Correct verb conjugations and sentence structure

#### RTL Support Validation
```python
# Example validation checks
def validate_hebrew_content(text):
    checks = [
        "Contains Hebrew characters (U+0590 to U+05FF)",
        "Proper RTL direction markers",
        "No mixed-direction issues", 
        "Correct Unicode normalization"
    ]
    return checks
```

### Image Quality

#### Technical Standards
- **Sharpness**: In-focus main subjects
- **Exposure**: Proper lighting, no over/under exposure
- **Color**: Natural food colors, consistent white balance
- **Composition**: Rule of thirds, appealing food styling

#### Mobile Optimization
- **Load Time**: < 3 seconds on 3G connection
- **Progressive Loading**: Support for progressive JPEG
- **Responsive**: Multiple sizes for different screen densities
- **Accessibility**: Alt text in Hebrew

### Data Integrity

#### Recipe Validation
- **Nutrition Accuracy**: Verified against USDA database
- **Keto Compliance**: Macro ratios within keto guidelines  
- **Ingredient Availability**: Available in Israeli markets
- **Kosher Status**: Verified kosher classifications

#### Consistency Checks
- **Units**: Consistent measurement units (metric)
- **Terminology**: Standardized Hebrew cooking terms
- **Categories**: Proper categorization
- **Tags**: Consistent tagging scheme

## Synchronization

### Firebase Storage Structure

```
ketocal-assets/
├── recipes/
│   ├── recipe_[uuid].json
│   └── recipes_index.json
├── images/
│   ├── original/
│   ├── optimized/
│   └── thumbnails/
├── videos/
│   ├── demos/
│   └── techniques/
├── icons/
│   ├── categories/
│   └── ui/
└── sync_manifest.json
```

### Sync Metadata

Each sync operation creates a manifest:

```json
{
  "version": "1.0",
  "sync_timestamp": "2024-01-15T10:30:00Z",
  "bucket": "ketocal-app.appspot.com",
  "upload_path": "ketocal-assets",
  "total_files": 156,
  "total_size_bytes": 45678901,
  "asset_types": {
    "recipes": {"uploaded": 25, "failed": 0, "total_size": 524288},
    "images": {"uploaded": 89, "failed": 2, "total_size": 41943040},
    "videos": {"uploaded": 12, "failed": 0, "total_size": 3145728},
    "icons": {"uploaded": 30, "failed": 0, "total_size": 65536}
  }
}
```

## Best Practices

### Content Creation

1. **Recipe Development**
   - Test all recipes in actual kitchens
   - Verify keto macros with nutrition calculator
   - Use common Israeli ingredients
   - Include prep and cooking time estimates

2. **Photography**
   - Use natural lighting when possible
   - Style food appetizingly but realistically  
   - Include process shots for complex recipes
   - Maintain consistent visual style

3. **Hebrew Content**
   - Write in clear, modern Hebrew
   - Use standard cooking terminology
   - Include RTL direction markers
   - Validate with native Hebrew speakers

### Technical Guidelines

1. **File Management**
   - Use descriptive, consistent file names
   - Include metadata in EXIF data
   - Version control all source files
   - Backup before processing

2. **Performance**
   - Optimize images for mobile consumption
   - Use progressive loading for large images
   - Implement lazy loading in the app
   - Monitor Firebase Storage quotas

3. **Accessibility**
   - Include alt text for all images
   - Ensure proper color contrast
   - Support screen readers with Hebrew RTL
   - Test with accessibility tools

This asset structure ensures that the KetoCal app provides a high-quality, culturally appropriate experience for Hebrew-speaking users following a ketogenic diet.