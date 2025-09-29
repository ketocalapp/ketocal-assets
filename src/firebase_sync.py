"""Firebase Storage synchronization utilities for KetoCal Assets."""

import json
import logging
import mimetypes
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from datetime import datetime

import firebase_admin
from firebase_admin import credentials, storage
from google.cloud import storage as gcs
from google.cloud.exceptions import GoogleCloudError

from .config import get_config


class FirebaseStorageSync:
    """Firebase Storage synchronization manager."""
    
    def __init__(self, credentials_path: Optional[str] = None):
        """Initialize Firebase Storage sync.
        
        Args:
            credentials_path: Path to Firebase service account credentials JSON
        """
        self.config = get_config()
        self.logger = logging.getLogger(__name__)
        
        # Initialize Firebase Admin SDK
        self._initialize_firebase(credentials_path)
        
        # Initialize Cloud Storage client
        self.bucket_name = self.config.firebase_storage_bucket
        self.bucket = storage.bucket(self.bucket_name)
        self.client = gcs.Client.from_service_account_json(
            self.credentials_path
        )
        self.gcs_bucket = self.client.bucket(self.bucket_name)
        
        # Upload path prefix
        self.upload_path = self.config.assets_upload_path
        
        # Track sync operations
        self.sync_stats = {
            "uploaded": 0,
            "failed": 0,
            "skipped": 0,
            "total_size": 0,
            "errors": []
        }
    
    def _initialize_firebase(self, credentials_path: Optional[str] = None) -> None:
        """Initialize Firebase Admin SDK."""
        self.credentials_path = credentials_path or self.config.firebase_credentials_path
        
        if not Path(self.credentials_path).exists():
            raise FileNotFoundError(
                f"Firebase credentials not found at {self.credentials_path}. "
                f"Please download your service account key and place it at this path."
            )
        
        try:
            # Check if Firebase is already initialized
            firebase_admin.get_app()
            self.logger.info("Firebase already initialized")
        except ValueError:
            # Initialize Firebase
            cred = credentials.Certificate(self.credentials_path)
            firebase_admin.initialize_app(cred, {
                'storageBucket': self.config.firebase_storage_bucket
            })
            self.logger.info("Firebase initialized successfully")
    
    def get_content_type(self, file_path: Path) -> str:
        """Get content type for a file."""
        content_type, _ = mimetypes.guess_type(str(file_path))
        
        # Default content types for common file types
        if not content_type:
            suffix = file_path.suffix.lower()
            content_type_map = {
                '.json': 'application/json',
                '.csv': 'text/csv',
                '.txt': 'text/plain',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.webp': 'image/webp',
                '.gif': 'image/gif',
                '.mp4': 'video/mp4',
                '.webm': 'video/webm',
                '.mov': 'video/quicktime',
            }
            content_type = content_type_map.get(suffix, 'application/octet-stream')
        
        return content_type
    
    def upload_file(
        self, 
        local_path: Path, 
        remote_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        overwrite: bool = True
    ) -> bool:
        """Upload a single file to Firebase Storage.
        
        Args:
            local_path: Local file path
            remote_path: Remote path in storage (if None, uses relative path)
            metadata: Additional metadata for the file
            overwrite: Whether to overwrite existing files
            
        Returns:
            bool: True if upload successful, False otherwise
        """
        try:
            if not local_path.exists():
                self.logger.error(f"Local file not found: {local_path}")
                return False
            
            # Determine remote path
            if remote_path is None:
                # Use relative path from assets directory
                try:
                    relative_path = local_path.relative_to(self.config.assets_base_path)
                    remote_path = f"{self.upload_path}/{relative_path}"
                except ValueError:
                    # File is outside assets directory, use filename
                    remote_path = f"{self.upload_path}/{local_path.name}"
            
            # Check if file already exists
            blob = self.gcs_bucket.blob(remote_path)
            if blob.exists() and not overwrite:
                self.logger.info(f"File already exists, skipping: {remote_path}")
                self.sync_stats["skipped"] += 1
                return True
            
            # Prepare metadata
            file_metadata = {
                'uploaded_at': datetime.now().isoformat(),
                'original_filename': local_path.name,
                'file_size': local_path.stat().st_size,
                'content_type': self.get_content_type(local_path),
            }
            
            if metadata:
                file_metadata.update(metadata)
            
            # Set content type and metadata
            blob.content_type = file_metadata['content_type']
            blob.metadata = {k: str(v) for k, v in file_metadata.items()}
            
            # Upload file
            with open(local_path, 'rb') as file_obj:
                blob.upload_from_file(file_obj)
            
            # Make file publicly accessible for app usage
            blob.make_public()
            
            self.logger.info(f"Uploaded: {local_path.name} -> {remote_path}")
            self.sync_stats["uploaded"] += 1
            self.sync_stats["total_size"] += local_path.stat().st_size
            
            return True
            
        except Exception as e:
            error_msg = f"Failed to upload {local_path}: {e}"
            self.logger.error(error_msg)
            self.sync_stats["failed"] += 1
            self.sync_stats["errors"].append(error_msg)
            return False
    
    def upload_directory(
        self, 
        local_dir: Path, 
        remote_prefix: Optional[str] = None,
        file_patterns: List[str] = None,
        exclude_patterns: List[str] = None
    ) -> Dict[str, Any]:
        """Upload entire directory to Firebase Storage.
        
        Args:
            local_dir: Local directory path
            remote_prefix: Remote path prefix
            file_patterns: File patterns to include (e.g., ['*.json', '*.jpg'])
            exclude_patterns: File patterns to exclude
            
        Returns:
            Dict with upload results
        """
        if not local_dir.exists() or not local_dir.is_dir():
            raise ValueError(f"Directory not found: {local_dir}")
        
        # Default patterns
        if file_patterns is None:
            file_patterns = ['*']
        if exclude_patterns is None:
            exclude_patterns = ['.*', '__pycache__', '*.tmp', '*.temp']
        
        # Reset stats
        self.sync_stats = {
            "uploaded": 0,
            "failed": 0,
            "skipped": 0,
            "total_size": 0,
            "errors": []
        }
        
        uploaded_files = []
        
        # Walk through directory
        for file_path in local_dir.rglob('*'):
            if file_path.is_file():
                # Check if file matches patterns
                should_include = any(file_path.match(pattern) for pattern in file_patterns)
                should_exclude = any(file_path.match(pattern) for pattern in exclude_patterns)
                
                if should_include and not should_exclude:
                    # Calculate remote path
                    relative_path = file_path.relative_to(local_dir)
                    if remote_prefix:
                        remote_path = f"{remote_prefix}/{relative_path}"
                    else:
                        remote_path = f"{self.upload_path}/{relative_path}"
                    
                    # Upload file
                    if self.upload_file(file_path, remote_path):
                        uploaded_files.append({
                            "local_path": str(file_path),
                            "remote_path": remote_path,
                            "size": file_path.stat().st_size
                        })
        
        return {
            "success": self.sync_stats["failed"] == 0,
            "stats": self.sync_stats,
            "uploaded_files": uploaded_files
        }
    
    def sync_assets(self, force_update: bool = False) -> Dict[str, Any]:
        """Sync all assets to Firebase Storage.
        
        Args:
            force_update: Whether to force update existing files
            
        Returns:
            Dict with sync results
        """
        self.logger.info("Starting asset synchronization...")
        
        results = {
            "recipes": None,
            "images": None,
            "videos": None,
            "icons": None,
            "data": None,
            "overall_success": True,
            "total_files": 0,
            "total_size": 0
        }
        
        # Sync each asset type
        asset_dirs = [
            ("recipes", self.config.assets_recipes_path, ['*.json']),
            ("images", self.config.assets_images_path, ['*.jpg', '*.jpeg', '*.png', '*.webp']),
            ("videos", self.config.assets_videos_path, ['*.mp4', '*.webm', '*.mov']),
            ("icons", self.config.assets_icons_path, ['*.png', '*.svg']),
            ("data", self.config.assets_data_path, ['*.csv', '*.json', '*.txt']),
        ]
        
        for asset_type, asset_dir, patterns in asset_dirs:
            if asset_dir.exists():
                self.logger.info(f"Syncing {asset_type}...")
                
                result = self.upload_directory(
                    asset_dir,
                    f"{self.upload_path}/{asset_type}",
                    patterns
                )
                
                results[asset_type] = result
                results["total_files"] += result["stats"]["uploaded"]
                results["total_size"] += result["stats"]["total_size"]
                
                if not result["success"]:
                    results["overall_success"] = False
                    
                self.logger.info(
                    f"{asset_type}: {result['stats']['uploaded']} uploaded, "
                    f"{result['stats']['failed']} failed, "
                    f"{result['stats']['skipped']} skipped"
                )
            else:
                self.logger.warning(f"{asset_type} directory not found: {asset_dir}")
        
        # Create sync manifest
        manifest = self.create_sync_manifest(results)
        manifest_path = self.config.assets_base_path / "sync_manifest.json"
        
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        
        # Upload manifest
        self.upload_file(manifest_path, f"{self.upload_path}/sync_manifest.json")
        
        self.logger.info(f"Asset sync completed. Total files: {results['total_files']}")
        return results
    
    def create_sync_manifest(self, sync_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create a manifest file with sync information."""
        manifest = {
            "version": "1.0",
            "sync_timestamp": datetime.now().isoformat(),
            "bucket": self.bucket_name,
            "upload_path": self.upload_path,
            "total_files": sync_results["total_files"],
            "total_size_bytes": sync_results["total_size"],
            "asset_types": {}
        }
        
        for asset_type in ["recipes", "images", "videos", "icons", "data"]:
            if sync_results[asset_type]:
                manifest["asset_types"][asset_type] = {
                    "uploaded": sync_results[asset_type]["stats"]["uploaded"],
                    "failed": sync_results[asset_type]["stats"]["failed"],
                    "skipped": sync_results[asset_type]["stats"]["skipped"],
                    "total_size": sync_results[asset_type]["stats"]["total_size"]
                }
        
        return manifest
    
    def download_file(self, remote_path: str, local_path: Path) -> bool:
        """Download a file from Firebase Storage.
        
        Args:
            remote_path: Remote file path in storage
            local_path: Local file path to save to
            
        Returns:
            bool: True if download successful, False otherwise
        """
        try:
            blob = self.gcs_bucket.blob(remote_path)
            
            if not blob.exists():
                self.logger.error(f"Remote file not found: {remote_path}")
                return False
            
            # Ensure local directory exists
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Download file
            blob.download_to_filename(str(local_path))
            
            self.logger.info(f"Downloaded: {remote_path} -> {local_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to download {remote_path}: {e}")
            return False
    
    def list_remote_files(self, prefix: Optional[str] = None) -> List[Dict[str, Any]]:
        """List files in Firebase Storage.
        
        Args:
            prefix: Path prefix to filter files
            
        Returns:
            List of file information dictionaries
        """
        try:
            prefix = prefix or self.upload_path
            blobs = self.gcs_bucket.list_blobs(prefix=prefix)
            
            files = []
            for blob in blobs:
                files.append({
                    "name": blob.name,
                    "size": blob.size,
                    "content_type": blob.content_type,
                    "created": blob.time_created.isoformat() if blob.time_created else None,
                    "updated": blob.updated.isoformat() if blob.updated else None,
                    "public_url": blob.public_url,
                    "metadata": blob.metadata or {}
                })
            
            return files
            
        except Exception as e:
            self.logger.error(f"Failed to list remote files: {e}")
            return []
    
    def delete_remote_file(self, remote_path: str) -> bool:
        """Delete a file from Firebase Storage.
        
        Args:
            remote_path: Remote file path to delete
            
        Returns:
            bool: True if deletion successful, False otherwise
        """
        try:
            blob = self.gcs_bucket.blob(remote_path)
            blob.delete()
            
            self.logger.info(f"Deleted remote file: {remote_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to delete {remote_path}: {e}")
            return False
    
    def get_public_url(self, remote_path: str) -> Optional[str]:
        """Get public URL for a file in Firebase Storage.
        
        Args:
            remote_path: Remote file path
            
        Returns:
            Public URL string or None if file not found
        """
        try:
            blob = self.gcs_bucket.blob(remote_path)
            if blob.exists():
                return blob.public_url
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get public URL for {remote_path}: {e}")
            return None