# KetoCal Assets

🥑 **Asset generation and management system for the KetoCal Hebrew keto mobile application**

This Python project provides comprehensive tools for generating, processing, and managing assets for the KetoCal Hebrew keto app, including Hebrew recipe data with RTL support, optimized images, icons, and Firebase Storage synchronization.

## ✨ Features

- **Hebrew/RTL Content Support**: Proper Hebrew text processing with right-to-left layout support
- **Recipe Generation**: Create and manage keto recipe data in JSON format with Hebrew content
- **Image Processing**: Optimize images for mobile consumption with WebP conversion and compression
- **Icon Generation**: Create app icons in multiple sizes with Hebrew category support
- **Firebase Integration**: Seamless sync to Google Cloud Storage/Firebase Storage
- **Asset Validation**: Comprehensive validation for content quality and compliance
- **Automation Scripts**: Command-line tools for generation, validation, and deployment

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Firebase project with Storage enabled
- Service account credentials for Firebase

### Installation

1. **Clone and setup the project:**
   ```bash
   cd ketocal-assets
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

2. **Configure Firebase:**
   ```bash
   # Copy environment template
   cp .env.template .env
   
   # Download your Firebase service account key and save as firebase-credentials.json
   # Update .env with your Firebase project details
   ```

3. **Generate sample assets:**
   ```bash
   python scripts/generate_assets.py --samples
   ```

4. **Validate assets:**
   ```bash
   python scripts/validate_assets.py
   ```

5. **Sync to Firebase:**
   ```bash
   python scripts/sync_to_firebase.py
   ```

## 📁 Project Structure

```
ketocal-assets/
├── 📄 README.md                    # This file
├── 📄 requirements.txt             # Python dependencies
├── 📄 pyproject.toml              # Project configuration
├── 📄 .env.template               # Environment variables template
├── 📁 assets/                     # Generated assets (synced to Firebase)
│   ├── 📁 images/                 # App images and photos
│   ├── 📁 videos/                 # Cooking instruction videos
│   ├── 📁 recipes/                # Hebrew recipe JSON files
│   ├── 📁 data/                   # CSV and data files
│   └── 📁 icons/                  # App icons and UI elements
├── 📁 src/                        # Python source code
│   ├── 📄 config.py              # Configuration management
│   ├── 📄 firebase_sync.py       # Firebase Storage utilities
│   ├── 📁 generators/             # Asset generation modules
│   └── 📁 utils/                  # Utility functions
├── 📁 scripts/                    # Automation scripts
│   ├── 📄 generate_assets.py     # Asset generation script
│   ├── 📄 sync_to_firebase.py    # Firebase sync script
│   └── 📄 validate_assets.py     # Asset validation script
├── 📁 tests/                      # Unit tests
└── 📁 docs/                       # Documentation
```

## 🔧 Configuration

### Environment Variables

Copy `.env.template` to `.env` and configure:

```bash
# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=firebase-credentials.json
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_PROJECT_ID=your-firebase-project-id

# Asset Configuration
ASSETS_BASE_PATH=./assets
ASSETS_UPLOAD_PATH=ketocal-assets

# Image Processing Settings
IMAGE_QUALITY=85
IMAGE_MAX_WIDTH=1920
IMAGE_MAX_HEIGHT=1080
WEBP_QUALITY=80

# Recipe Configuration
DEFAULT_RECIPE_LANGUAGE=he
DEFAULT_TEXT_DIRECTION=rtl
```

### Firebase Setup

1. Create a Firebase project at https://console.firebase.google.com
2. Enable Firebase Storage
3. Generate a service account key:
   - Go to Project Settings → Service Accounts
   - Click "Generate new private key"
   - Save the JSON file as `firebase-credentials.json` in the project root

## 📱 Usage

### Generate Assets

```bash
# Generate all asset types with sample data
python scripts/generate_assets.py --samples

# Generate specific asset types
python scripts/generate_assets.py --type recipes --type icons

# Generate to custom directory
python scripts/generate_assets.py --output-dir /path/to/assets
```

### Validate Assets

```bash
# Validate all assets
python scripts/validate_assets.py

# Validate specific types
python scripts/validate_assets.py --type recipes --type images

# Get detailed validation report
python scripts/validate_assets.py --detailed --output-report validation_report.json
```

### Sync to Firebase

```bash
# Sync all assets
python scripts/sync_to_firebase.py

# Sync specific asset type
python scripts/sync_to_firebase.py --asset-type recipes

# Force update existing files
python scripts/sync_to_firebase.py --force

# Dry run (preview what would be synced)
python scripts/sync_to_firebase.py --dry-run
```

## 🍽️ Recipe Format

Hebrew recipes are stored in JSON format with proper RTL support:

```json
{
  "id": "unique-recipe-id",
  "name": "סלמון קטוגני בתנור",
  "category": "דגים",
  "prep_time": "30 דקות",
  "ingredients": [
    "500 גרם פילה סלמון",
    "2 כפות שמן זית",
    "1 כף רוזמרין קצוץ"
  ],
  "instructions": [
    "חממו תנור ל-200 מעלות",
    "שטפו ויבשו את הסלמון",
    "אפו 15-20 דקות"
  ],
  "nutrition": {
    "carbs": 3.2,
    "protein": 35.6,
    "fat": 18.4,
    "calories": 298
  },
  "kosher": "פרווה",
  "tags": ["קל להכנה", "עשיר בחלבון"],
  "diet_options": ["ketogenic", "gluten-free"],
  "language": "he",
  "text_direction": "rtl",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}
```

## 🖼️ Image Processing

The system automatically processes images for mobile optimization:

- **Resize**: Limit to mobile-friendly dimensions (max 1920x1080)
- **Optimize**: Compress while maintaining quality
- **WebP Conversion**: Create modern WebP versions for better compression
- **Thumbnails**: Generate thumbnail versions for listings
- **Quality Validation**: Check image quality and provide recommendations

### Supported Image Formats

- Input: JPEG, PNG, BMP, TIFF, GIF
- Output: JPEG, PNG, WebP (optimized for mobile)

## 🎨 Icon Generation

Automatically generates icons for:

- **Recipe Categories**: Hebrew category names with emoji symbols
- **Nutrition Types**: Carbs, Protein, Fat, Calories with color coding
- **UI Elements**: Navigation, actions, and interface icons
- **Multiple Sizes**: 24px, 32px, 48px, 64px, 96px, 128px, 192px, 256px, 512px

## 🧪 Testing

Run the test suite:

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=src --cov-report=html
```

## 🛠️ Development

### Adding New Asset Types

1. Create a new generator in `src/generators/`
2. Add validation logic in `src/utils/validation.py`
3. Update scripts to include the new asset type
4. Add tests in `tests/`

### Hebrew Content Guidelines

- Use UTF-8 encoding for all files
- Include RTL markers for proper text direction
- Validate Hebrew content using the `HebrewTextProcessor`
- Test with various Hebrew text lengths and combinations

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Run validation: `python scripts/validate_assets.py`
5. Submit a pull request

## 🔍 Troubleshooting

### Common Issues

**Firebase Authentication Error**
```bash
# Ensure credentials file exists and is valid
ls -la firebase-credentials.json
# Check Firebase project ID in .env matches your project
```

**Hebrew Text Display Issues**
```bash
# Validate Hebrew content
python scripts/validate_assets.py --type recipes --detailed
```

**Image Processing Errors**
```bash
# Check image file permissions and formats
python -c "from src.generators import ImageProcessor; ImageProcessor().validate_image_quality('path/to/image.jpg')"
```

**Missing Dependencies**
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

## 📚 Documentation

- [Setup Guide](docs/setup.md) - Detailed setup instructions
- [Asset Structure](docs/asset_structure.md) - Asset organization guide
- [Firebase Integration](docs/firebase_integration.md) - Firebase setup and usage

## 📄 License

MIT License - see LICENSE file for details.

## 🤝 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting guide
- Review the documentation in the `docs/` directory

---

**Built with ❤️ for the Hebrew keto community** 🥑🇮🇱