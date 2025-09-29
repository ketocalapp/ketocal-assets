# Setup Guide

Complete setup instructions for the KetoCal Assets project.

## Prerequisites

### System Requirements

- **Python 3.9 or higher**
- **Git** (for version control)
- **Firebase project** with Storage enabled
- **macOS/Linux/Windows** (tested on all platforms)

### Python Dependencies

The project uses modern Python with type hints and requires:
- `python-dotenv` for environment configuration
- `firebase-admin` for Firebase integration
- `Pillow` and `opencv-python` for image processing
- `pydantic` for data validation
- `click` and `rich` for CLI interfaces
- `python-bidi` and `arabic-reshaper` for Hebrew/RTL support

## Installation Steps

### 1. Project Setup

```bash
# Clone or navigate to the project directory
cd ketocal-assets

# Create a Python virtual environment
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Upgrade pip to latest version
pip install --upgrade pip

# Install project dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -e ".[dev]"
```

### 2. Environment Configuration

```bash
# Copy the environment template
cp .env.template .env

# Edit the .env file with your settings
nano .env  # or use your preferred editor
```

Configure the following variables in `.env`:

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

# Development Settings
DEBUG=false
LOG_LEVEL=INFO
```

### 3. Firebase Setup

#### Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Click "Create a project" or select existing project
3. Enable Firebase Storage:
   - Go to Storage in the left sidebar
   - Click "Get started"
   - Choose security rules (start in test mode for development)
   - Select a storage location (prefer closer to your users)

#### Generate Service Account Key

1. In Firebase Console, go to Project Settings (gear icon)
2. Go to "Service accounts" tab
3. Click "Generate new private key"
4. Download the JSON file
5. Save it as `firebase-credentials.json` in the project root
6. **Important**: Add this file to `.gitignore` (already included)

#### Configure Storage Security Rules

For production, update Firebase Storage security rules:

```javascript
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    // Allow read access to all users for app assets
    match /ketocal-assets/{allPaths=**} {
      allow read: if true;
      allow write: if false; // Only allow writes from admin/server
    }
  }
}
```

### 4. Verify Installation

```bash
# Test the configuration
python -c "from src.config import get_config; print('Config loaded successfully')"

# Test Firebase credentials
python -c "from src.firebase_sync import FirebaseStorageSync; print('Firebase connection works')"

# Run validation on empty project
python scripts/validate_assets.py --type structure
```

## Development Setup

### IDE Configuration

#### VS Code
Install recommended extensions:
- Python
- Python Docstring Generator
- Hebrew Language Pack (for RTL support)

#### PyCharm
- Enable Hebrew/RTL support in Editor settings
- Configure Python interpreter to use the virtual environment

### Git Configuration

```bash
# Configure git to handle Hebrew files properly
git config core.quotepath false
git config core.precomposeUnicode true

# Add pre-commit hooks (optional)
pip install pre-commit
pre-commit install
```

### Testing Setup

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests to verify setup
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## Platform-Specific Notes

### macOS

```bash
# Install Homebrew if not present
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.9+ if needed
brew install python@3.9

# For OpenCV support (image processing)
brew install opencv
```

### Ubuntu/Debian

```bash
# Install Python and development tools
sudo apt update
sudo apt install python3.9 python3.9-venv python3.9-dev python3-pip

# Install image processing libraries
sudo apt install libopencv-dev python3-opencv

# Install Hebrew font support
sudo apt install fonts-noto
```

### Windows

```powershell
# Install Python from python.org or Microsoft Store
# Ensure Python is in PATH

# Install Visual C++ Build Tools for some dependencies
# Download from Microsoft website

# For Hebrew support, install Hebrew language pack
# Settings > Time & Language > Language > Add Hebrew
```

## Troubleshooting

### Common Installation Issues

#### 1. Python Version Issues
```bash
# Check Python version
python --version

# If using older Python, install newer version
# On macOS with Homebrew:
brew install python@3.9
```

#### 2. Package Installation Failures
```bash
# Clear pip cache
pip cache purge

# Update pip and setuptools
pip install --upgrade pip setuptools wheel

# Install packages one by one to identify issues
pip install -r requirements.txt --verbose
```

#### 3. OpenCV Installation Issues
```bash
# Alternative OpenCV installation
pip install opencv-python-headless

# On macOS, if opencv fails:
brew install opencv
pip install opencv-python --no-cache-dir
```

#### 4. Firebase Connection Issues
```bash
# Verify credentials file exists
ls -la firebase-credentials.json

# Test Firebase connectivity
python -c "
import firebase_admin
from firebase_admin import credentials, storage
cred = credentials.Certificate('firebase-credentials.json')
firebase_admin.initialize_app(cred, {'storageBucket': 'your-bucket.appspot.com'})
print('Firebase connected successfully')
"
```

#### 5. Hebrew Text Display Issues
```bash
# Install Hebrew fonts (Linux)
sudo apt install fonts-dejavu fonts-liberation fonts-noto

# Test Hebrew support
python -c "
from src.utils.hebrew_utils import HebrewTextProcessor
processor = HebrewTextProcessor()
print(processor.format_hebrew_text('שלום עולם'))
"
```

### Performance Optimization

#### For Large Image Processing
```bash
# Increase memory limits for image processing
export OPENCV_IO_MAX_IMAGE_PIXELS=1000000000

# Use faster image processing (install if needed)
pip install pillow-simd
```

#### For Firebase Sync
```bash
# Enable parallel uploads (set in .env)
FIREBASE_PARALLEL_UPLOADS=true
FIREBASE_CHUNK_SIZE=8388608  # 8MB chunks
```

## Next Steps

After successful setup:

1. **Generate Sample Assets**:
   ```bash
   python scripts/generate_assets.py --samples
   ```

2. **Validate Setup**:
   ```bash
   python scripts/validate_assets.py
   ```

3. **Test Firebase Sync**:
   ```bash
   python scripts/sync_to_firebase.py --dry-run
   ```

4. **Setup Google Cloud SDK for Manual Sync**:

⏺ Perfect! Your assets have been successfully synced to Firebase Storage. The sync uploaded 70 files totaling 1.4 MiB to
  gs://ketocal-800b9.firebasestorage.app/assets.

  For future syncs, you can use:
  - Full sync (with deletions): gsutil -m rsync -r -d ./assets gs://ketocal-800b9.firebasestorage.app/assets
  - Incremental sync (no deletions): gsutil -m rsync -r ./assets gs://ketocal-800b9.firebasestorage.app/assets
  
   ```bash
   # Install Google Cloud SDK (macOS with Homebrew)
   brew install google-cloud-sdk
   
   # Or install directly
   curl https://sdk.cloud.google.com | bash
   exec -l $SHELL
   
   # Authenticate with Google Cloud
   gcloud auth login
   
   # Sync assets to Firebase Storage
   gsutil -m rsync -r -d ./assets gs://your-bucket-name/assets
   ```

5. **Read Documentation**:
   - [Asset Structure Guide](asset_structure.md)
   - [Firebase Integration Guide](firebase_integration.md)

## Support

If you encounter issues not covered here:

1. Check the main [README.md](../README.md) troubleshooting section
2. Verify all prerequisites are met
3. Check the logs in `firebase_sync.log` and `asset_generation.log`
4. Create an issue with:
   - Your operating system
   - Python version
   - Error messages
   - Steps to reproduce