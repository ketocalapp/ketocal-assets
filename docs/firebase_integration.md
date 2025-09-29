# Firebase Integration Guide

Complete guide for integrating KetoCal Assets with Firebase Storage and services.

## Overview

This guide covers Firebase project setup, storage configuration, security rules, and integration with the KetoCal mobile application.

## Firebase Project Setup

### 1. Create Firebase Project

1. **Navigate to Firebase Console**
   - Go to [Firebase Console](https://console.firebase.google.com)
   - Sign in with Google account

2. **Create New Project**
   ```
   Project Name: KetoCal App
   Project ID: ketocal-app (or your preferred ID)
   Analytics: Enable (recommended for usage tracking)
   ```

3. **Configure Project Settings**
   - Set default location (prefer closest to your users)
   - Configure support email
   - Enable required APIs

### 2. Enable Firebase Services

#### Firebase Storage
```bash
# In Firebase Console:
# 1. Go to Storage in left sidebar
# 2. Click "Get started"
# 3. Set security rules (see Security section below)
# 4. Choose storage location (e.g., europe-west1 for EU)
```

#### Firebase Authentication (Optional)
```bash
# For user management:
# 1. Go to Authentication > Sign-in method
# 2. Enable Anonymous authentication for testing
# 3. Enable Email/Password for production
# 4. Configure additional providers as needed
```

#### Firestore Database (Optional)
```bash
# For app data:
# 1. Go to Firestore Database
# 2. Create database in production mode
# 3. Choose location matching Storage
```

### 3. Generate Service Account

1. **Create Service Account**
   - Go to Project Settings → Service Accounts
   - Select "Firebase Admin SDK"
   - Click "Generate new private key"
   - Download JSON file

2. **Secure the Credentials**
   ```bash
   # Save as firebase-credentials.json in project root
   mv ~/Downloads/ketocal-app-firebase-adminsdk-xxxxx.json firebase-credentials.json
   
   # Set proper permissions (Unix systems)
   chmod 600 firebase-credentials.json
   
   # Add to .gitignore (already included in template)
   echo "firebase-credentials.json" >> .gitignore
   ```

## Storage Configuration

### Bucket Structure

```
gs://ketocal-app.appspot.com/
├── ketocal-assets/              # Main assets directory
│   ├── recipes/                 # Recipe JSON files
│   │   ├── recipe_[uuid].json
│   │   └── recipes_index.json
│   ├── images/                  # Recipe and app images
│   │   ├── original/
│   │   ├── optimized/
│   │   └── thumbnails/
│   ├── videos/                  # Cooking videos
│   │   ├── demos/
│   │   └── techniques/
│   ├── icons/                   # App icons
│   │   ├── categories/
│   │   ├── nutrition/
│   │   └── ui/
│   ├── data/                    # Structured data
│   │   ├── nutrition_data.csv
│   │   └── conversions.csv
│   └── sync_manifest.json       # Sync metadata
├── user-uploads/                # User-generated content
└── temp/                        # Temporary files
```

### Storage Rules

Configure Firebase Storage security rules for the KetoCal app:

```javascript
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    // Public read access to app assets
    match /ketocal-assets/{allPaths=**} {
      allow read: if true;
      allow write: if false; // Only server can write
    }
    
    // User uploads (authenticated users only)
    match /user-uploads/{userId}/{allPaths=**} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
    
    // Temporary files (authenticated users, limited time)
    match /temp/{allPaths=**} {
      allow read, write: if request.auth != null && 
        resource.timeCreated > (request.time - duration.value(1, 'h'));
    }
    
    // Deny all other access
    match /{allPaths=**} {
      allow read, write: if false;
    }
  }
}
```

### Advanced Security Rules

For production environments with more granular control:

```javascript
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    // Helper functions
    function isAuthenticated() {
      return request.auth != null;
    }
    
    function isAdmin() {
      return isAuthenticated() && 
        request.auth.token.admin == true;
    }
    
    function isPremiumUser() {
      return isAuthenticated() && 
        request.auth.token.premium == true;
    }
    
    // App assets - public read, admin write
    match /ketocal-assets/recipes/{recipeId} {
      allow read: if true;
      allow write: if isAdmin();
    }
    
    match /ketocal-assets/images/{imageId} {
      allow read: if true;
      allow write: if isAdmin();
    }
    
    // Premium content
    match /ketocal-assets/premium/{allPaths=**} {
      allow read: if isPremiumUser();
      allow write: if isAdmin();
    }
    
    // User content
    match /user-uploads/{userId}/{allPaths=**} {
      allow read, write: if isAuthenticated() && 
        request.auth.uid == userId;
      
      // File size limit (5MB)
      allow write: if request.resource.size < 5 * 1024 * 1024;
    }
  }
}
```

## Python Integration

### Configuration

Update your `.env` file with Firebase details:

```bash
# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=firebase-credentials.json
FIREBASE_STORAGE_BUCKET=ketocal-app.appspot.com
FIREBASE_PROJECT_ID=ketocal-app

# Storage Configuration  
ASSETS_UPLOAD_PATH=ketocal-assets
FIREBASE_PARALLEL_UPLOADS=true
FIREBASE_CHUNK_SIZE=8388608  # 8MB chunks
FIREBASE_TIMEOUT=300         # 5 minutes
```

### Basic Usage

```python
from src.firebase_sync import FirebaseStorageSync
from src.config import get_config

# Initialize
config = get_config()
firebase_sync = FirebaseStorageSync()

# Upload single file
success = firebase_sync.upload_file(
    local_path=Path("assets/recipes/recipe_123.json"),
    remote_path="ketocal-assets/recipes/recipe_123.json"
)

# Upload directory
results = firebase_sync.upload_directory(
    local_dir=Path("assets/images"),
    remote_prefix="ketocal-assets/images",
    file_patterns=["*.jpg", "*.png", "*.webp"]
)

# Sync all assets
sync_results = firebase_sync.sync_assets(force_update=False)
```

### Advanced Usage

```python
# Custom metadata
metadata = {
    "content_language": "he",
    "recipe_category": "דגים",
    "keto_friendly": "true",
    "created_by": "ketocal-assets-generator"
}

firebase_sync.upload_file(
    local_path=recipe_file,
    metadata=metadata
)

# Batch operations with progress tracking
from rich.progress import Progress

with Progress() as progress:
    task = progress.add_task("Uploading...", total=100)
    
    def progress_callback(current, total):
        progress.update(task, completed=(current/total)*100)
    
    firebase_sync.upload_directory(
        local_dir=images_dir,
        progress_callback=progress_callback
    )
```

## Mobile App Integration

### Flutter/Dart Configuration

1. **Add Firebase to Flutter Project**
   ```bash
   # Install FlutterFire CLI
   dart pub global activate flutterfire_cli
   
   # Configure Firebase
   flutterfire configure --project=ketocal-app
   ```

2. **Add Dependencies (pubspec.yaml)**
   ```yaml
   dependencies:
     firebase_core: ^2.24.2
     firebase_storage: ^11.6.0
     cached_network_image: ^3.3.0
     
   dev_dependencies:
     firebase_storage_mocks: ^0.6.1  # For testing
   ```

3. **Initialize Firebase (main.dart)**
   ```dart
   import 'package:firebase_core/firebase_core.dart';
   import 'firebase_options.dart';
   
   void main() async {
     WidgetsFlutterBinding.ensureInitialized();
     await Firebase.initializeApp(
       options: DefaultFirebaseOptions.currentPlatform,
     );
     runApp(MyApp());
   }
   ```

### Asset Loading Service

```dart
// services/asset_service.dart
import 'package:firebase_storage/firebase_storage.dart';
import 'package:cached_network_image/cached_network_image.dart';

class AssetService {
  static const String basePath = 'ketocal-assets';
  final FirebaseStorage _storage = FirebaseStorage.instance;
  
  // Get recipe data
  Future<Map<String, dynamic>> getRecipe(String recipeId) async {
    try {
      final ref = _storage.ref('$basePath/recipes/recipe_$recipeId.json');
      final data = await ref.getData();
      return json.decode(utf8.decode(data!));
    } catch (e) {
      throw Exception('Failed to load recipe: $e');
    }
  }
  
  // Get all recipes index
  Future<Map<String, dynamic>> getRecipesIndex() async {
    final ref = _storage.ref('$basePath/recipes/recipes_index.json');
    final data = await ref.getData();
    return json.decode(utf8.decode(data!));
  }
  
  // Get image URL
  String getImageUrl(String imagePath) {
    return _storage.ref('$basePath/images/$imagePath').getDownloadURL() as String;
  }
  
  // Get optimized image widget
  Widget getOptimizedImage(String imagePath, {double? width, double? height}) {
    return CachedNetworkImage(
      imageUrl: getImageUrl('optimized/$imagePath'),
      width: width,
      height: height,
      placeholder: (context, url) => CircularProgressIndicator(),
      errorWidget: (context, url, error) => 
        CachedNetworkImage(
          imageUrl: getImageUrl('original/$imagePath'),
          errorWidget: (context, url, error) => Icon(Icons.error),
        ),
    );
  }
}
```

### Recipe Display Widget

```dart
// widgets/recipe_card.dart
class RecipeCard extends StatelessWidget {
  final Map<String, dynamic> recipe;
  
  const RecipeCard({Key? key, required this.recipe}) : super(key: key);
  
  @override
  Widget build(BuildContext context) {
    return Card(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Recipe image
          AssetService().getOptimizedImage(
            recipe['image'],
            width: double.infinity,
            height: 200,
          ),
          
          Padding(
            padding: EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Recipe name (RTL support)
                Directionality(
                  textDirection: TextDirection.rtl,
                  child: Text(
                    recipe['name'],
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                ),
                
                SizedBox(height: 8),
                
                // Category and prep time
                Row(
                  children: [
                    Icon(Icons.category),
                    SizedBox(width: 8),
                    Directionality(
                      textDirection: TextDirection.rtl,
                      child: Text(recipe['category']),
                    ),
                    Spacer(),
                    Icon(Icons.timer),
                    SizedBox(width: 8),
                    Directionality(
                      textDirection: TextDirection.rtl,
                      child: Text(recipe['prep_time']),
                    ),
                  ],
                ),
                
                SizedBox(height: 12),
                
                // Nutrition info
                NutritionRow(nutrition: recipe['nutrition']),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
```

## Performance Optimization

### CDN Configuration

Enable Firebase CDN for global content delivery:

```javascript
// Firebase hosting configuration (firebase.json)
{
  "hosting": {
    "public": "build",
    "rewrites": [
      {
        "source": "/api/assets/**",
        "destination": "https://storage.googleapis.com/ketocal-app.appspot.com/ketocal-assets/**"
      }
    ],
    "headers": [
      {
        "source": "**/*.@(jpg|jpeg|png|webp)",
        "headers": [
          {
            "key": "Cache-Control",
            "value": "max-age=31536000"
          }
        ]
      },
      {
        "source": "**/*.json",
        "headers": [
          {
            "key": "Cache-Control", 
            "value": "max-age=3600"
          }
        ]
      }
    ]
  }
}
```

### Caching Strategy

```dart
// services/cache_service.dart
class CacheService {
  static const Duration recipeCacheDuration = Duration(hours: 24);
  static const Duration imageCacheDuration = Duration(days: 7);
  
  // Cache recipes locally
  Future<void> cacheRecipes() async {
    final prefs = await SharedPreferences.getInstance();
    final assetService = AssetService();
    
    try {
      final index = await assetService.getRecipesIndex();
      final recipes = <String, dynamic>{};
      
      for (final recipe in index['recipes']) {
        final recipeData = await assetService.getRecipe(recipe['id']);
        recipes[recipe['id']] = recipeData;
      }
      
      await prefs.setString('cached_recipes', json.encode(recipes));
      await prefs.setInt('recipes_cache_time', DateTime.now().millisecondsSinceEpoch);
    } catch (e) {
      print('Failed to cache recipes: $e');
    }
  }
  
  // Load from cache if available and fresh
  Future<Map<String, dynamic>?> getCachedRecipes() async {
    final prefs = await SharedPreferences.getInstance();
    final cacheTime = prefs.getInt('recipes_cache_time') ?? 0;
    final isExpired = DateTime.now().millisecondsSinceEpoch - cacheTime > 
                     recipeCacheDuration.inMilliseconds;
    
    if (isExpired) return null;
    
    final cachedData = prefs.getString('cached_recipes');
    return cachedData != null ? json.decode(cachedData) : null;
  }
}
```

## Monitoring and Analytics

### Firebase Analytics

```dart
// Track asset usage
class AnalyticsService {
  static FirebaseAnalytics analytics = FirebaseAnalytics.instance;
  
  static Future<void> trackRecipeView(String recipeId, String category) async {
    await analytics.logEvent(
      name: 'recipe_view',
      parameters: {
        'recipe_id': recipeId,
        'category': category,
        'language': 'he',
      },
    );
  }
  
  static Future<void> trackImageLoad(String imagePath, bool fromCache) async {
    await analytics.logEvent(
      name: 'image_load',
      parameters: {
        'image_path': imagePath,
        'from_cache': fromCache,
      },
    );
  }
}
```

### Performance Monitoring

```python
# monitoring/firebase_monitor.py
import logging
from google.cloud import monitoring_v3
from datetime import datetime, timedelta

class FirebaseMonitor:
    def __init__(self, project_id):
        self.project_id = project_id
        self.client = monitoring_v3.MetricServiceClient()
        
    def get_storage_usage(self):
        """Get Firebase Storage usage metrics."""
        project_name = f"projects/{self.project_id}"
        
        # Query storage usage
        interval = monitoring_v3.TimeInterval({
            "end_time": datetime.now(),
            "start_time": datetime.now() - timedelta(days=1)
        })
        
        results = self.client.list_time_series(
            request={
                "name": project_name,
                "filter": 'metric.type="storage.googleapis.com/storage/total_bytes"',
                "interval": interval,
            }
        )
        
        return list(results)
    
    def get_download_metrics(self):
        """Get asset download metrics."""
        # Implementation for tracking downloads
        pass
```

## Troubleshooting

### Common Issues

#### 1. Authentication Errors
```bash
# Check credentials file
python -c "
import json
with open('firebase-credentials.json') as f:
    creds = json.load(f)
    print(f'Project ID: {creds.get(\"project_id\")}')
    print(f'Client Email: {creds.get(\"client_email\")}')
"

# Test connection
python -c "
from src.firebase_sync import FirebaseStorageSync
sync = FirebaseStorageSync()
files = sync.list_remote_files()
print(f'Found {len(files)} files')
"
```

#### 2. Upload Failures
```python
# Debug upload issues
import logging
logging.basicConfig(level=logging.DEBUG)

firebase_sync = FirebaseStorageSync()
result = firebase_sync.upload_file(
    local_path=Path("test_file.txt"),
    remote_path="test/test_file.txt"
)
```

#### 3. Permission Errors
```javascript
// Test storage rules
// In Firebase Console → Storage → Rules
// Add temporary rule for debugging:
allow read, write: if true; // REMOVE IN PRODUCTION
```

#### 4. Mobile App Issues
```dart
// Debug asset loading
try {
  final recipe = await AssetService().getRecipe('test-recipe');
  print('Recipe loaded: ${recipe['name']}');
} catch (e) {
  print('Failed to load recipe: $e');
  
  // Check network connectivity
  final connectivity = await Connectivity().checkConnectivity();
  print('Network status: $connectivity');
}
```

### Performance Issues

#### Slow Uploads
```python
# Optimize upload performance
firebase_sync = FirebaseStorageSync()

# Use larger chunks for big files
firebase_sync.chunk_size = 16 * 1024 * 1024  # 16MB

# Enable parallel uploads
firebase_sync.parallel_uploads = True
firebase_sync.max_workers = 4
```

#### Slow Downloads in App
```dart
// Implement progressive loading
class ProgressiveImage extends StatefulWidget {
  final String imagePath;
  
  @override
  _ProgressiveImageState createState() => _ProgressiveImageState();
}

class _ProgressiveImageState extends State<ProgressiveImage> {
  @override
  Widget build(BuildContext context) {
    return CachedNetworkImage(
      imageUrl: AssetService().getImageUrl('thumbnails/${widget.imagePath}'),
      placeholder: (context, url) => Container(
        color: Colors.grey[300],
        child: Center(child: CircularProgressIndicator()),
      ),
      imageBuilder: (context, imageProvider) => FadeInImage(
        placeholder: imageProvider,
        image: CachedNetworkImageProvider(
          AssetService().getImageUrl('optimized/${widget.imagePath}'),
        ),
      ),
    );
  }
}
```

This Firebase integration provides a robust, scalable foundation for the KetoCal app's asset delivery system with proper security, performance optimization, and Hebrew/RTL support.