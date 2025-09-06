from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import logging

from app.database import get_db
from app.services.file_service import FileService
from app.services.property_service import PropertyService
from app.schemas.common import ApiResponse
from app.utils.responses import create_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/properties/{property_id}/images", response_model=ApiResponse)
async def upload_property_images(
    property_id: UUID,
    files: List[UploadFile] = File(..., description="Image files to upload (JPEG, PNG, GIF, WebP)"),
    db: Session = Depends(get_db)
):
    """
    Upload images for a property
    
    **Features:**
    - Automatic thumbnail generation (150px, 300px, 600px, 800px)
    - Image optimization for web
    - Security validation (file type, size, content)
    - EXIF orientation handling
    
    **Limits:**
    - Max file size: 50MB per file
    - Supported formats: JPEG, PNG, GIF, WebP
    - Max dimensions: 10,000x10,000 pixels
    """
    
    logger.info(f"Upload request for property {property_id}: {len(files)} images")
    
    # Validate property exists
    property_service = PropertyService(db)
    property_obj = property_service.get_property_by_id(property_id)
    if not property_obj:
        logger.warning(f"Property not found: {property_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Validate file count
    if len(files) > 20:  # Reasonable limit
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too many files (max 20 per upload)"
        )
    
    # Upload files
    file_service = FileService()
    
    try:
        uploaded_files = await file_service.upload_property_files(
            str(property_id), files, "images"
        )
        
        # Update property with new images
        current_images = property_obj.fotos or []
        current_images.extend(uploaded_files)
        
        # Update property in database
        updated_property = property_service.update_property(
            property_id, 
            {"fotos": current_images}
        )
        
        if not updated_property:
            logger.error(f"Failed to update property {property_id} with new images")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update property with uploaded images"
            )
        
        logger.info(f"Successfully uploaded {len(uploaded_files)} images for property {property_id}")
        
        return create_response(
            data={
                "uploaded_files": uploaded_files,
                "total_images": len(current_images),
                "thumbnails_generated": sum(1 for f in uploaded_files if f.get('thumbnails'))
            },
            message=f"Successfully uploaded {len(uploaded_files)} images with thumbnails"
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (from validation)
        raise
    except Exception as e:
        logger.error(f"Unexpected error uploading images for property {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error during image upload: {str(e)}"
        )

@router.post("/properties/{property_id}/videos", response_model=ApiResponse)
async def upload_property_videos(
    property_id: UUID,
    files: List[UploadFile] = File(..., description="Video files (MP4, WebM, MOV, AVI)"),
    db: Session = Depends(get_db)
):
    """
    Upload videos for a property
    
    **Supported formats:** MP4, WebM, MOV, AVI  
    **Max file size:** 50MB per video  
    **Max files:** 10 per upload
    """
    
    logger.info(f"Video upload request for property {property_id}: {len(files)} videos")
    
    # Validate property exists
    property_service = PropertyService(db)
    property_obj = property_service.get_property_by_id(property_id)
    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Validate file count
    if len(files) > 10:  # Videos are larger, lower limit
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too many videos (max 10 per upload)"
        )
    
    file_service = FileService()
    
    try:
        uploaded_files = await file_service.upload_property_files(
            str(property_id), files, "videos"
        )
        
        # Update property with new videos
        current_videos = property_obj.videos or []
        current_videos.extend(uploaded_files)
        
        updated_property = property_service.update_property(
            property_id, 
            {"videos": current_videos}
        )
        
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update property with uploaded videos"
            )
        
        logger.info(f"Successfully uploaded {len(uploaded_files)} videos for property {property_id}")
        
        return create_response(
            data={
                "uploaded_files": uploaded_files,
                "total_videos": len(current_videos)
            },
            message=f"Successfully uploaded {len(uploaded_files)} videos"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading videos for property {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error during video upload: {str(e)}"
        )

@router.post("/properties/{property_id}/documents", response_model=ApiResponse)
async def upload_property_documents(
    property_id: UUID,
    files: List[UploadFile] = File(..., description="Document files (PDF, DOC, DOCX, TXT)"),
    db: Session = Depends(get_db)
):
    """
    Upload documents for a property
    
    **Supported formats:** PDF, DOC, DOCX, TXT  
    **Max file size:** 50MB per document  
    **Use cases:** Contracts, floor plans, certificates, etc.
    """
    
    logger.info(f"Document upload request for property {property_id}: {len(files)} documents")
    
    property_service = PropertyService(db)
    property_obj = property_service.get_property_by_id(property_id)
    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Validate file count
    if len(files) > 15:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too many documents (max 15 per upload)"
        )
    
    file_service = FileService()
    
    try:
        uploaded_files = await file_service.upload_property_files(
            str(property_id), files, "documents"
        )
        
        # Update property with new documents
        current_docs = property_obj.documentos or []
        current_docs.extend(uploaded_files)
        
        updated_property = property_service.update_property(
            property_id, 
            {"documentos": current_docs}
        )
        
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update property with uploaded documents"
            )
        
        logger.info(f"Successfully uploaded {len(uploaded_files)} documents for property {property_id}")
        
        return create_response(
            data={
                "uploaded_files": uploaded_files,
                "total_documents": len(current_docs)
            },
            message=f"Successfully uploaded {len(uploaded_files)} documents"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading documents for property {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error during document upload: {str(e)}"
        )

@router.delete("/properties/{property_id}/files/{file_hash}", response_model=ApiResponse)
async def delete_property_file(
    property_id: UUID,
    file_hash: str,
    db: Session = Depends(get_db)
):
    """
    Delete a specific file from property by hash
    
    **Note:** This removes the file from disk and updates the property record
    """
    
    logger.info(f"Delete file request for property {property_id}, hash: {file_hash}")
    
    property_service = PropertyService(db)
    property_obj = property_service.get_property_by_id(property_id)
    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    file_service = FileService()
    
    try:
        # Find and remove file from property arrays
        found_file = False
        file_type = None
        
        # Check images
        if property_obj.fotos:
            original_count = len(property_obj.fotos)
            property_obj.fotos = [f for f in property_obj.fotos if f.get('hash') != file_hash]
            if len(property_obj.fotos) < original_count:
                found_file = True
                file_type = "image"
            
        # Check videos  
        if property_obj.videos:
            original_count = len(property_obj.videos)
            property_obj.videos = [f for f in property_obj.videos if f.get('hash') != file_hash]
            if len(property_obj.videos) < original_count:
                found_file = True
                file_type = "video"
            
        # Check documents
        if property_obj.documentos:
            original_count = len(property_obj.documentos)
            property_obj.documentos = [f for f in property_obj.documentos if f.get('hash') != file_hash]
            if len(property_obj.documentos) < original_count:
                found_file = True
                file_type = "document"
        
        if not found_file:
            logger.warning(f"File with hash {file_hash} not found in property {property_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found in property"
            )
        
        # Update property in database
        updated_property = property_service.update_property(property_id, {
            "fotos": property_obj.fotos,
            "videos": property_obj.videos, 
            "documentos": property_obj.documentos
        })
        
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update property after file deletion"
            )
        
        # Delete physical file and thumbnails
        file_deleted = await file_service.delete_file_by_hash(str(property_id), file_hash)
        
        if not file_deleted:
            logger.warning(f"File {file_hash} removed from database but not found on disk")
        
        logger.info(f"Successfully deleted {file_type} file {file_hash} from property {property_id}")
        
        return create_response(
            message="File deleted successfully",
            data={"file_type": file_type, "hash": file_hash}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file {file_hash} from property {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error during file deletion: {str(e)}"
        )

@router.get("/properties/{property_id}/files", response_model=ApiResponse)
async def list_property_files(
    property_id: UUID,
    db: Session = Depends(get_db)
):
    """
    List all files for a property
    
    **Returns:** Organized lists of images, videos, and documents with metadata
    """
    
    property_service = PropertyService(db)
    property_obj = property_service.get_property_by_id(property_id)
    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Get file counts
    image_count = len(property_obj.fotos) if property_obj.fotos else 0
    video_count = len(property_obj.videos) if property_obj.videos else 0
    document_count = len(property_obj.documentos) if property_obj.documentos else 0
    
    logger.info(f"Listed files for property {property_id}: {image_count} images, {video_count} videos, {document_count} documents")
    
    return create_response(
        data={
            "images": property_obj.fotos or [],
            "videos": property_obj.videos or [],
            "documents": property_obj.documentos or [],
            "summary": {
                "total_images": image_count,
                "total_videos": video_count,
                "total_documents": document_count,
                "total_files": image_count + video_count + document_count
            }
        },
        message=f"Found {image_count + video_count + document_count} files"
    )

@router.get("/storage/stats", response_model=ApiResponse)
async def get_storage_stats():
    """
    Get storage usage statistics
    
    **Returns:** Total storage used, file counts, and storage path info
    **Note:** Admin endpoint - consider adding authentication
    """
    
    file_service = FileService()
    
    try:
        stats = file_service.get_storage_stats()
        
        logger.info(f"Storage stats requested: {stats.get('total_size_mb', 0)}MB used")
        
        return create_response(
            data=stats,
            message="Storage statistics retrieved"
        )
        
    except Exception as e:
        logger.error(f"Error getting storage stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving storage statistics"
        )