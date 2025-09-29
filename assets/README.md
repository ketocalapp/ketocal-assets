# Assets Directory

This directory contains all generated assets for the KetoCal Hebrew app that will be synced to Firebase Storage.

## Directory Structure

### `/images/`
App images including:
- Food photos for recipes
- Category images
- UI illustrations
- Background images

Supported formats: JPEG, PNG, WebP
Recommended sizes: 1920x1080 (max), optimized for mobile

### `/videos/`
Cooking instruction videos:
- Recipe preparation videos
- Technique demonstrations
- Tips and tutorials

Supported formats: MP4, WebM
Recommended: H.264 encoding, max 1080p resolution

### `/recipes/`
Recipe data in JSON format:
- Individual recipe files (recipe_[id].json)
- Recipe collections (categories.json)
- Nutrition data
- Hebrew content with RTL support

### `/data/`
Structured data files:
- Nutrition information (CSV)
- Ingredient databases
- Food categories
- Conversion tables

### `/icons/`
App icons and UI elements:
- Category icons
- Navigation icons
- Status icons
- Various sizes (24px, 32px, 48px, 64px, 128px)

## File Naming Convention

- Use kebab-case for filenames
- Include language suffix for localized content: `_he` for Hebrew
- Use descriptive names: `keto-chicken-recipe_he.json`
- Include size in icon names: `category-meat-64px.png`

## RTL and Hebrew Support

All text content should:
- Use UTF-8 encoding
- Support Hebrew characters (אבגד...)
- Include proper RTL text direction markers
- Follow Hebrew typography standards