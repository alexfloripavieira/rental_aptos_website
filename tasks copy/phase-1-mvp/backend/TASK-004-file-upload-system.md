# TASK-004: File Upload System - FastAPI

**Fase**: Phase 1 MVP  
**Módulo**: Backend  
**Prioridade**: P0 (Critical)  
**Estimativa**: 6h  
**Status**: IN_PROGRESS  

---

## 📋 Descrição

Implementar sistema completo de upload de arquivos para FastAPI com processamento de imagens, geração de thumbnails, validações de segurança e armazenamento local otimizado para hosting brasileiro.

##  Critérios de Aceite

**Functional Requirements:**
- [ ] Upload múltiplo de arquivos (imagens, vídeos, documentos)
- [ ] Geração automática de thumbnails (150px, 300px, 600px, 800px)
- [ ] Validação de tipos de arquivo e tamanhos
- [ ] Organização por property_id em diretórios
- [ ] Integração com modelo Property (JSONB fields)
- [ ] Progress tracking para uploads grandes

**Technical Requirements:**
- [ ] Async file handling com FastAPI
- [ ] PIL/Pillow para processamento de imagens
- [ ] Path sanitization para segurança
- [ ] MIME type validation rigorosa
- [ ] Error handling abrangente

**Quality Requirements:**
- [ ] Tests com coverage > 85%
- [ ] Security validations implementadas
- [ ] Performance otimizada para VPS

## 📦 Dependências

**Required (Blockers):**
- **TASK-001**: Environment Setup - FastAPI configurado
- **TASK-002**: Database Models - Property model com JSONB
- **TASK-003**: Basic Endpoints - API estrutura base

##  Recursos Necessários

**Documentation:**
- **PIL Documentation**: https://pillow.readthedocs.io/ - Image processing
- **FastAPI Upload**: https://fastapi.tiangolo.com/tutorial/request-files/ - File handling

**Libraries Required:**
- **Pillow 10.1.0**: Image processing e thumbnails
- **python-multipart**: FastAPI multipart support
- **aiofiles**: Async file operations

##  Arquivos a Criar

```
app/
├── services/
│   ├── file_service.py          # Core file operations
│   └── image_service.py         # Image processing
├── utils/
│   ├── file_validators.py       # Security validations
│   └── file_storage.py         # Storage management
├── api/v1/endpoints/
│   └── upload.py               # Upload endpoints
└── static/uploads/             # Storage directory
    └── properties/
        └── {property_id}/
            ├── images/
            ├── videos/
            └── documents/
```

## 🛠️ Implementação

### Step 1: File Service Core
```python
# app/services/file_service.py
import os
import uuid
import aiofiles
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import UploadFile, HTTPException
from PIL import Image
import hashlib
import mimetypes

class FileService:
    def __init__(self):
        self.base_upload_path = Path("app/static/uploads")
        self.max_file_size = 50 * 1024 * 1024  # 50MB
        self.allowed_image_types = {
            'image/jpeg', 'image/png', 'image/gif', 'image/webp'
        }
        self.allowed_video_types = {
            'video/mp4', 'video/webm', 'video/quicktime'
        }
        self.allowed_document_types = {
            'application/pdf', 'application/msword', 
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
        
        # Ensure base directory exists
        self.base_upload_path.mkdir(parents=True, exist_ok=True)

    async def upload_property_files(
        self, 
        property_id: str, 
        files: List[UploadFile],
        file_type: str = "images"
    ) -> List[Dict[str, Any]]:
        """Upload files for a property"""
        
        # Create property directory structure
        property_dir = self.base_upload_path / "properties" / property_id
        type_dir = property_dir / file_type
        type_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded_files = []
        
        for file in files:
            try:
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
                
                # Process based on type
                file_info = await self._process_file(
                    file_path, file.filename, file.content_type, 
                    property_id, file_type, len(content)
                )
                
                uploaded_files.append(file_info)
                
            except Exception as e:
                # Clean up on error
                if 'file_path' in locals() and file_path.exists():
                    file_path.unlink()
                raise HTTPException(
                    status_code=400, 
                    detail=f"Error uploading {file.filename}: {str(e)}"
                )
        
        return uploaded_files

    async def _validate_file(self, file: UploadFile, file_type: str):
        """Validate file security and constraints"""
        
        # Check file size
        content = await file.read()
        await file.seek(0)  # Reset for later reading
        
        if len(content) > self.max_file_size:
            raise ValueError(f"File too large: {len(content)} bytes")
        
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
        
        if file.content_type not in allowed_types and detected_mime not in allowed_types:
            raise ValueError(f"Invalid file type: {file.content_type}")
        
        # Additional security checks
        self._validate_filename_security(file.filename)
        
        # Check for malicious content (basic)
        if file_type == "images":
            await self._validate_image_content(content)

    def _validate_filename_security(self, filename: str):
        """Validate filename for security issues"""
        if not filename:
            raise ValueError("Filename cannot be empty")
        
        # Check for path traversal
        if '..' in filename or '/' in filename or '\\' in filename:
            raise ValueError("Invalid characters in filename")
        
        # Check for executable extensions
        dangerous_extensions = {'.exe', '.bat', '.sh', '.php', '.jsp', '.asp'}
        file_ext = self._get_file_extension(filename).lower()
        if file_ext in dangerous_extensions:
            raise ValueError("Executable files not allowed")

    async def _validate_image_content(self, content: bytes):
        """Validate image content for security"""
        try:
            # Try to open with PIL to validate it's a real image
            from io import BytesIO
            image = Image.open(BytesIO(content))
            image.verify()
        except Exception:
            raise ValueError("Invalid image file")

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
        
        file_info = {
            'filename': file_path.name,
            'original_name': original_filename,
            'path': f"/static/uploads/properties/{property_id}/{file_type}/{file_path.name}",
            'size': file_size,
            'hash': file_hash,
            'type': file_type.rstrip('s'),  # images -> image
            'mime_type': content_type,
            'uploaded_at': self._get_current_timestamp()
        }
        
        # Generate thumbnails for images
        if file_type == "images":
            thumbnails = await self._generate_thumbnails(file_path)
            file_info['thumbnails'] = thumbnails
        
        return file_info

    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of file"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def _get_file_extension(self, filename: str) -> str:
        """Get file extension safely"""
        return Path(filename).suffix.lower()

    def _get_current_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
```

### Step 2: Image Processing Service
```python
# app/services/image_service.py
from pathlib import Path
from typing import Dict, List
from PIL import Image, ImageOps
import asyncio
import logging

logger = logging.getLogger(__name__)

class ImageService:
    def __init__(self):
        self.thumbnail_sizes = [150, 300, 600, 800]
        self.jpeg_quality = 85
        self.webp_quality = 80

    async def generate_thumbnails(self, image_path: Path) -> Dict[str, str]:
        """Generate multiple thumbnail sizes"""
        thumbnails = {}
        
        try:
            # Run image processing in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            thumbnails = await loop.run_in_executor(
                None, self._process_image_thumbnails, image_path
            )
        except Exception as e:
            logger.error(f"Error generating thumbnails for {image_path}: {e}")
            
        return thumbnails

    def _process_image_thumbnails(self, image_path: Path) -> Dict[str, str]:
        """Process image thumbnails synchronously"""
        thumbnails = {}
        
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary (handles RGBA, P modes)
                if img.mode in ('RGBA', 'P'):
                    # Create white background for transparency
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1])
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Auto-orient image based on EXIF data
                img = ImageOps.exif_transpose(img)
                
                # Generate thumbnails for each size
                for size in self.thumbnail_sizes:
                    thumb_info = self._create_thumbnail(img, image_path, size)
                    if thumb_info:
                        thumbnails[f"thumb_{size}"] = thumb_info
                        
        except Exception as e:
            logger.error(f"Error processing image {image_path}: {e}")
            
        return thumbnails

    def _create_thumbnail(self, img: Image.Image, original_path: Path, size: int) -> str:
        """Create single thumbnail"""
        try:
            # Create copy for thumbnail
            thumb_img = img.copy()
            
            # Calculate dimensions maintaining aspect ratio
            thumb_img.thumbnail((size, size), Image.Resampling.LANCZOS)
            
            # Generate thumbnail filename
            thumb_name = f"thumb_{size}_{original_path.stem}.jpg"
            thumb_path = original_path.parent / thumb_name
            
            # Save optimized thumbnail
            thumb_img.save(
                thumb_path, 
                'JPEG', 
                quality=self.jpeg_quality, 
                optimize=True,
                progressive=True
            )
            
            return thumb_name
            
        except Exception as e:
            logger.error(f"Error creating thumbnail {size}px: {e}")
            return None

    def optimize_image(self, image_path: Path, max_width: int = 1920) -> bool:
        """Optimize original image for web"""
        try:
            with Image.open(image_path) as img:
                if img.width > max_width:
                    # Calculate new height maintaining aspect ratio
                    ratio = max_width / img.width
                    new_height = int(img.height * ratio)
                    
                    # Resize image
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                    
                    # Save optimized version
                    img.save(
                        image_path,
                        quality=self.jpeg_quality,
                        optimize=True
                    )
                    return True
        except Exception as e:
            logger.error(f"Error optimizing image {image_path}: {e}")
            
        return False
```

### Step 3: Upload Endpoints
```python
# app/api/v1/endpoints/upload.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.services.file_service import FileService
from app.services.property_service import PropertyService
from app.schemas.common import ApiResponse
from app.utils.responses import create_response, create_error_response

router = APIRouter()

@router.post("/properties/{property_id}/images", response_model=ApiResponse)
async def upload_property_images(
    property_id: UUID,
    files: List[UploadFile] = File(..., description="Image files to upload"),
    db: Session = Depends(get_db)
):
    """
    Upload images for a property
    
    - **property_id**: UUID of the property
    - **files**: List of image files (JPEG, PNG, GIF, WebP)
    - **Max size per file**: 50MB
    - **Generates**: Automatic thumbnails (150px, 300px, 600px, 800px)
    """
    
    # Validate property exists
    property_service = PropertyService(db)
    property = property_service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Upload files
    file_service = FileService()
    
    try:
        uploaded_files = await file_service.upload_property_files(
            str(property_id), files, "images"
        )
        
        # Update property with new images
        current_images = property.fotos or []
        current_images.extend(uploaded_files)
        
        property_service.update_property(property_id, {"fotos": current_images})
        
        return create_response(
            data={
                "uploaded_files": uploaded_files,
                "total_images": len(current_images)
            },
            message=f"Successfully uploaded {len(uploaded_files)} images"
        )
        
    except Exception as e:
        return create_error_response(
            message="Error uploading images",
            errors=[str(e)]
        )

@router.post("/properties/{property_id}/videos", response_model=ApiResponse)
async def upload_property_videos(
    property_id: UUID,
    files: List[UploadFile] = File(..., description="Video files to upload"),
    db: Session = Depends(get_db)
):
    """Upload videos for a property"""
    
    property_service = PropertyService(db)
    property = property_service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    file_service = FileService()
    
    try:
        uploaded_files = await file_service.upload_property_files(
            str(property_id), files, "videos"
        )
        
        # Update property with new videos
        current_videos = property.videos or []
        current_videos.extend(uploaded_files)
        
        property_service.update_property(property_id, {"videos": current_videos})
        
        return create_response(
            data={
                "uploaded_files": uploaded_files,
                "total_videos": len(current_videos)
            },
            message=f"Successfully uploaded {len(uploaded_files)} videos"
        )
        
    except Exception as e:
        return create_error_response(
            message="Error uploading videos",
            errors=[str(e)]
        )

@router.post("/properties/{property_id}/documents", response_model=ApiResponse)
async def upload_property_documents(
    property_id: UUID,
    files: List[UploadFile] = File(..., description="Document files to upload"),
    db: Session = Depends(get_db)
):
    """Upload documents for a property"""
    
    property_service = PropertyService(db)
    property = property_service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    file_service = FileService()
    
    try:
        uploaded_files = await file_service.upload_property_files(
            str(property_id), files, "documents"
        )
        
        # Update property with new documents
        current_docs = property.documentos or []
        current_docs.extend(uploaded_files)
        
        property_service.update_property(property_id, {"documentos": current_docs})
        
        return create_response(
            data={
                "uploaded_files": uploaded_files,
                "total_documents": len(current_docs)
            },
            message=f"Successfully uploaded {len(uploaded_files)} documents"
        )
        
    except Exception as e:
        return create_error_response(
            message="Error uploading documents",
            errors=[str(e)]
        )

@router.delete("/properties/{property_id}/files/{file_hash}")
async def delete_property_file(
    property_id: UUID,
    file_hash: str,
    db: Session = Depends(get_db)
):
    """Delete a specific file from property"""
    
    property_service = PropertyService(db)
    property = property_service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    file_service = FileService()
    
    try:
        # Find and remove file from all arrays
        removed = False
        
        # Check images
        if property.fotos:
            property.fotos = [f for f in property.fotos if f.get('hash') != file_hash]
            removed = True
            
        # Check videos  
        if property.videos:
            property.videos = [f for f in property.videos if f.get('hash') != file_hash]
            removed = True
            
        # Check documents
        if property.documentos:
            property.documentos = [f for f in property.documentos if f.get('hash') != file_hash]
            removed = True
        
        if not removed:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Update property
        property_service.update_property(property_id, {
            "fotos": property.fotos,
            "videos": property.videos, 
            "documentos": property.documentos
        })
        
        # Delete physical file
        await file_service.delete_file_by_hash(str(property_id), file_hash)
        
        return create_response(message="File deleted successfully")
        
    except Exception as e:
        return create_error_response(
            message="Error deleting file",
            errors=[str(e)]
        )

@router.get("/properties/{property_id}/files")
async def list_property_files(
    property_id: UUID,
    db: Session = Depends(get_db)
):
    """List all files for a property"""
    
    property_service = PropertyService(db)
    property = property_service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    return create_response(
        data={
            "images": property.fotos or [],
            "videos": property.videos or [],
            "documents": property.documentos or []
        }
    )
```

##  Validação

### Tests de Upload
```python
# tests/test_file_upload.py
import pytest
from fastapi.testclient import TestClient
from io import BytesIO
from PIL import Image

def test_upload_property_images(client: TestClient):
    """Test image upload functionality"""
    
    # Create test image
    image = Image.new('RGB', (800, 600), color='red')
    img_buffer = BytesIO()
    image.save(img_buffer, format='JPEG')
    img_buffer.seek(0)
    
    files = {
        "files": ("test.jpg", img_buffer, "image/jpeg")
    }
    
    response = client.post(
        "/api/v1/upload/properties/test-uuid/images",
        files=files
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "uploaded_files" in data["data"]
    assert "thumbnails" in data["data"]["uploaded_files"][0]

def test_upload_invalid_file_type(client: TestClient):
    """Test rejection of invalid file types"""
    
    files = {
        "files": ("malware.exe", BytesIO(b"fake exe"), "application/x-executable")
    }
    
    response = client.post(
        "/api/v1/upload/properties/test-uuid/images",
        files=files
    )
    
    assert response.status_code == 400

def test_upload_oversized_file(client: TestClient):
    """Test rejection of oversized files"""
    
    # Create 51MB file
    large_content = b"x" * (51 * 1024 * 1024)
    files = {
        "files": ("large.jpg", BytesIO(large_content), "image/jpeg")
    }
    
    response = client.post(
        "/api/v1/upload/properties/test-uuid/images", 
        files=files
    )
    
    assert response.status_code == 400
```

### Comandos de Verificação
```bash
# Install new dependencies
pip install Pillow aiofiles python-multipart

# Create upload directory
mkdir -p app/static/uploads/properties

# Test upload endpoint
curl -X POST "http://localhost:8000/api/v1/upload/properties/test-uuid/images" \
  -F "files=@test-image.jpg" \
  -H "Content-Type: multipart/form-data"

# Run tests
pytest tests/test_file_upload.py -v

# Check generated thumbnails
ls app/static/uploads/properties/test-uuid/images/
```

##  Próximas Tasks

**Direct Dependencies (what becomes unblocked):**
- **TASK-025**: File Upload Component - Frontend component for uploads
- **TASK-027**: Contract Generation Flow - Uses uploaded documents

**Integration Points:**
- Property endpoints now support file operations
- Frontend can implement upload UI
- Contract system can use uploaded documents

##  Notas de Implementação

**Security Measures:**
- MIME type validation + file extension checking
- Path traversal protection
- File size limits (50MB per file)
- Image content validation with PIL
- Malicious file extension blocking

**Performance Optimizations:**
- Async file operations
- Thread pool for image processing
- Progressive JPEG thumbnails
- Optimized image sizes for web

**Storage Strategy:**
- Organized directory structure by property
- Hash-based file integrity
- Thumbnail generation for all sizes
- Easy cleanup on property deletion

This implementation provides a secure, scalable file upload system optimized for Brazilian VPS hosting with local storage.