import os
import uuid
import aiofiles
from pathlib import Path
from typing import List, Dict, Any
from fastapi import UploadFile, HTTPException
from PIL import Image
import hashlib
import mimetypes
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class FileService:
    def __init__(self):
        self.base_upload_path = Path("app/static/uploads")
        self.max_file_size = 50 * 1024 * 1024  # 50MB
        self.allowed_image_types = {
            'image/jpeg', 'image/png', 'image/gif', 'image/webp'
        }
        self.allowed_video_types = {
            'video/mp4', 'video/webm', 'video/quicktime', 'video/avi'
        }
        self.allowed_document_types = {
            'application/pdf', 'application/msword', 
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'text/plain'
        }
        
        # Ensure base directory exists
        self.base_upload_path.mkdir(parents=True, exist_ok=True)

    async def upload_property_files(
        self, 
        property_id: str, 
        files: List[UploadFile],
        file_type: str = "images"
    ) -> List[Dict[str, Any]]:
        """Upload files for a property with validation and processing"""
        
        if not files:
            raise ValueError("No files provided")
        
        # Create property directory structure
        property_dir = self.base_upload_path / "properties" / property_id
        type_dir = property_dir / file_type
        type_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded_files = []
        
        for file in files:
            file_path = None
            try:
                logger.info(f"Processing file: {file.filename} for property {property_id}")
                
                # Validate file
                await self._validate_file(file, file_type)
                
                # Generate unique filename
                file_extension = self._get_file_extension(file.filename)
                unique_filename = f"{uuid.uuid4()}{file_extension}"
                file_path = type_dir / unique_filename
                
                # Save file
                content = await file.read()
                async with aiofiles.open(file_path, 'wb') as f:
                    await f.write(content)
                
                logger.info(f"File saved: {file_path}")
                
                # Process based on type
                file_info = await self._process_file(
                    file_path, file.filename, file.content_type, 
                    property_id, file_type, len(content)
                )
                
                uploaded_files.append(file_info)
                logger.info(f"File processed successfully: {unique_filename}")
                
            except Exception as e:
                logger.error(f"Error uploading {file.filename}: {e}")
                # Clean up on error
                if file_path and file_path.exists():
                    try:
                        file_path.unlink()
                        logger.info(f"Cleaned up failed upload: {file_path}")
                    except Exception as cleanup_error:
                        logger.error(f"Error cleaning up file: {cleanup_error}")
                
                raise HTTPException(
                    status_code=400, 
                    detail=f"Error uploading {file.filename}: {str(e)}"
                )
        
        logger.info(f"Successfully uploaded {len(uploaded_files)} files for property {property_id}")
        return uploaded_files

    async def _validate_file(self, file: UploadFile, file_type: str):
        """Validate file security and constraints"""
        
        if not file.filename:
            raise ValueError("Filename cannot be empty")
        
        # Check file size by reading content
        content = await file.read()
        await file.seek(0)  # Reset for later reading
        
        if len(content) > self.max_file_size:
            raise ValueError(f"File too large: {len(content)} bytes (max: {self.max_file_size})")
        
        if len(content) == 0:
            raise ValueError("File is empty")
        
        # Check MIME type
        detected_mime = mimetypes.guess_type(file.filename)[0]
        
        if file_type == "images":
            allowed_types = self.allowed_image_types
        elif file_type == "videos":
            allowed_types = self.allowed_video_types
        elif file_type == "documents":
            allowed_types = self.allowed_document_types
        else:
            raise ValueError(f"Invalid file type: {file_type}")
        
        # Validate MIME type (check both reported and detected)
        mime_valid = (file.content_type in allowed_types or 
                     detected_mime in allowed_types)
        
        if not mime_valid:
            raise ValueError(f"Invalid file type: {file.content_type}. Allowed: {allowed_types}")
        
        # Additional security checks
        self._validate_filename_security(file.filename)
        
        # Check for malicious content (basic)
        if file_type == "images":
            await self._validate_image_content(content)

    def _validate_filename_security(self, filename: str):
        """Validate filename for security issues"""
        
        # Check for path traversal
        if '..' in filename or '/' in filename or '\\' in filename:
            raise ValueError("Invalid characters in filename (path traversal attempt)")
        
        # Check for executable extensions
        dangerous_extensions = {
            '.exe', '.bat', '.sh', '.php', '.jsp', '.asp', '.aspx',
            '.js', '.vbs', '.ps1', '.cmd', '.com', '.scr', '.msi'
        }
        file_ext = self._get_file_extension(filename).lower()
        if file_ext in dangerous_extensions:
            raise ValueError(f"Executable files not allowed: {file_ext}")
        
        # Check for hidden files or system files
        if filename.startswith('.') or filename.startswith('~'):
            raise ValueError("Hidden or system files not allowed")
        
        # Check filename length
        if len(filename) > 255:
            raise ValueError("Filename too long")

    async def _validate_image_content(self, content: bytes):
        """Validate image content for security"""
        try:
            # Try to open with PIL to validate it's a real image
            from io import BytesIO
            with Image.open(BytesIO(content)) as image:
                image.verify()
                
                # Additional checks
                if image.width > 10000 or image.height > 10000:
                    raise ValueError("Image dimensions too large")
                    
        except Exception as e:
            raise ValueError(f"Invalid or corrupted image file: {str(e)}")

    async def _process_file(
        self, 
        file_path: Path, 
        original_filename: str,
        content_type: str,
        property_id: str,
        file_type: str,
        file_size: int
    ) -> Dict[str, Any]:
        """Process uploaded file and generate metadata"""
        
        file_hash = self._calculate_file_hash(file_path)
        
        # Construct URL path for serving files
        url_path = f"/static/uploads/properties/{property_id}/{file_type}/{file_path.name}"
        
        file_info = {
            'filename': file_path.name,
            'original_name': original_filename,
            'path': url_path,
            'size': file_size,
            'hash': file_hash,
            'type': file_type.rstrip('s'),  # images -> image
            'mime_type': content_type,
            'uploaded_at': datetime.now().isoformat()
        }
        
        # Generate thumbnails for images
        if file_type == "images":
            from .image_service import ImageService
            image_service = ImageService()
            thumbnails = await image_service.generate_thumbnails(file_path, property_id)
            file_info['thumbnails'] = thumbnails
            
            # Optimize original image
            await image_service.optimize_image_async(file_path)
        
        return file_info

    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of file"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            logger.error(f"Error calculating hash for {file_path}: {e}")
            return ""

    def _get_file_extension(self, filename: str) -> str:
        """Get file extension safely"""
        return Path(filename).suffix.lower()

    async def delete_file_by_hash(self, property_id: str, file_hash: str) -> bool:
        """Delete file and its thumbnails by hash"""
        try:
            property_dir = self.base_upload_path / "properties" / property_id
            
            # Search in all subdirectories
            for file_type in ["images", "videos", "documents"]:
                type_dir = property_dir / file_type
                if not type_dir.exists():
                    continue
                
                # Find files with matching hash
                for file_path in type_dir.glob("*"):
                    if file_path.is_file():
                        if self._calculate_file_hash(file_path) == file_hash:
                            # Delete main file
                            file_path.unlink()
                            logger.info(f"Deleted file: {file_path}")
                            
                            # Delete thumbnails if image
                            if file_type == "images":
                                self._delete_thumbnails(file_path)
                            
                            return True
            
            logger.warning(f"File with hash {file_hash} not found for property {property_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error deleting file with hash {file_hash}: {e}")
            return False

    def _delete_thumbnails(self, original_file_path: Path):
        """Delete thumbnail files for an image"""
        try:
            stem = original_file_path.stem
            parent_dir = original_file_path.parent
            
            # Delete thumbnail files
            for thumb_file in parent_dir.glob(f"thumb_*_{stem}.*"):
                thumb_file.unlink()
                logger.info(f"Deleted thumbnail: {thumb_file}")
                
        except Exception as e:
            logger.error(f"Error deleting thumbnails for {original_file_path}: {e}")

    async def cleanup_property_files(self, property_id: str) -> bool:
        """Delete all files for a property"""
        try:
            property_dir = self.base_upload_path / "properties" / property_id
            if property_dir.exists():
                import shutil
                shutil.rmtree(property_dir)
                logger.info(f"Deleted all files for property {property_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error cleaning up files for property {property_id}: {e}")
            return False

    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage usage statistics"""
        try:
            total_size = 0
            file_count = 0
            
            for root, dirs, files in os.walk(self.base_upload_path):
                for file in files:
                    file_path = Path(root) / file
                    total_size += file_path.stat().st_size
                    file_count += 1
            
            return {
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "file_count": file_count,
                "base_path": str(self.base_upload_path)
            }
        except Exception as e:
            logger.error(f"Error getting storage stats: {e}")
            return {"error": str(e)}