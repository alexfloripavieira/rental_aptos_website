import pytest
import asyncio
from fastapi.testclient import TestClient
from io import BytesIO
from PIL import Image
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from app.main import app
from app.services.file_service import FileService
from app.services.image_service import ImageService

client = TestClient(app)

class TestFileUpload:
    
    @pytest.fixture
    def test_image(self):
        """Create a test JPEG image"""
        image = Image.new('RGB', (800, 600), color='red')
        img_buffer = BytesIO()
        image.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        return img_buffer

    @pytest.fixture 
    def test_large_image(self):
        """Create a large test image"""
        image = Image.new('RGB', (2000, 1500), color='blue')
        img_buffer = BytesIO()
        image.save(img_buffer, format='JPEG', quality=95)
        img_buffer.seek(0)
        return img_buffer

    @pytest.fixture
    def test_pdf(self):
        """Create a test PDF content"""
        pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n%%EOF"
        return BytesIO(pdf_content)

    @pytest.fixture
    def malicious_file(self):
        """Create a malicious file content"""
        exe_content = b"MZ\x90\x00"  # PE header
        return BytesIO(exe_content)

    @pytest.mark.asyncio
    async def test_file_service_upload_images(self, test_image):
        """Test FileService image upload"""
        
        # Create mock UploadFile
        from fastapi import UploadFile
        upload_file = UploadFile(
            filename="test.jpg", 
            file=test_image, 
            content_type="image/jpeg"
        )
        
        file_service = FileService()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Override base path for testing
            file_service.base_upload_path = Path(temp_dir)
            
            # Upload files
            result = await file_service.upload_property_files(
                "test-property-123", 
                [upload_file], 
                "images"
            )
            
            # Verify results
            assert len(result) == 1
            file_info = result[0]
            
            assert file_info['original_name'] == "test.jpg"
            assert file_info['type'] == "image"
            assert file_info['mime_type'] == "image/jpeg"
            assert file_info['size'] > 0
            assert 'hash' in file_info
            assert 'thumbnails' in file_info
            
            # Verify file was saved
            property_dir = Path(temp_dir) / "properties" / "test-property-123" / "images"
            assert property_dir.exists()
            
            # Check if thumbnails were created
            thumbnail_files = list(property_dir.glob("thumb_*"))
            assert len(thumbnail_files) > 0

    @pytest.mark.asyncio 
    async def test_file_service_validation_oversized(self):
        """Test file size validation"""
        
        # Create oversized content (51MB)
        large_content = b"x" * (51 * 1024 * 1024)
        
        upload_file = Mock()
        upload_file.filename = "large.jpg"
        upload_file.content_type = "image/jpeg"
        upload_file.read = asyncio.coroutine(lambda: large_content)
        upload_file.seek = asyncio.coroutine(lambda x: None)
        
        file_service = FileService()
        
        with pytest.raises(Exception) as exc_info:
            await file_service.upload_property_files(
                "test-property", 
                [upload_file], 
                "images"
            )
        
        assert "too large" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_file_service_validation_malicious(self, malicious_file):
        """Test malicious file validation"""
        
        upload_file = Mock()
        upload_file.filename = "malware.exe"
        upload_file.content_type = "application/x-executable"
        upload_file.read = asyncio.coroutine(lambda: malicious_file.getvalue())
        upload_file.seek = asyncio.coroutine(lambda x: None)
        
        file_service = FileService()
        
        with pytest.raises(Exception) as exc_info:
            await file_service.upload_property_files(
                "test-property",
                [upload_file],
                "images"
            )
        
        error_msg = str(exc_info.value).lower()
        assert "invalid file type" in error_msg or "executable" in error_msg

    @pytest.mark.asyncio
    async def test_file_service_validation_path_traversal(self, test_image):
        """Test path traversal attack prevention"""
        
        upload_file = Mock()
        upload_file.filename = "../../../etc/passwd"
        upload_file.content_type = "image/jpeg"
        upload_file.read = asyncio.coroutine(lambda: test_image.getvalue())
        upload_file.seek = asyncio.coroutine(lambda x: None)
        
        file_service = FileService()
        
        with pytest.raises(Exception) as exc_info:
            await file_service.upload_property_files(
                "test-property",
                [upload_file], 
                "images"
            )
        
        assert "invalid characters" in str(exc_info.value).lower()

    def test_image_service_thumbnail_generation(self):
        """Test thumbnail generation"""
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test image file
            test_image_path = Path(temp_dir) / "test.jpg"
            image = Image.new('RGB', (1000, 800), color='green')
            image.save(test_image_path, 'JPEG')
            
            # Generate thumbnails
            image_service = ImageService()
            thumbnails = image_service._process_image_thumbnails(test_image_path, "test-property")
            
            # Verify thumbnails
            assert len(thumbnails) == 4  # 150, 300, 600, 800
            assert 'thumb_150' in thumbnails
            assert 'thumb_300' in thumbnails
            assert 'thumb_600' in thumbnails  
            assert 'thumb_800' in thumbnails
            
            # Check thumbnail files exist
            for size in [150, 300, 600, 800]:
                thumb_path = test_image_path.parent / f"thumb_{size}_test.jpg"
                assert thumb_path.exists()
                
                # Verify thumbnail dimensions
                with Image.open(thumb_path) as thumb:
                    assert thumb.width <= size
                    assert thumb.height <= size

    def test_image_service_optimization(self):
        """Test image optimization"""
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create large test image
            test_image_path = Path(temp_dir) / "large.jpg"
            image = Image.new('RGB', (3000, 2000), color='blue')
            image.save(test_image_path, 'JPEG', quality=100)
            
            original_size = test_image_path.stat().st_size
            
            # Optimize image
            image_service = ImageService()
            result = image_service._optimize_image_sync(test_image_path)
            
            assert result == True
            
            # Check if image was resized
            with Image.open(test_image_path) as optimized:
                assert optimized.width <= 1920
                assert optimized.height <= 1080
            
            # Check if file size was reduced
            optimized_size = test_image_path.stat().st_size
            assert optimized_size < original_size

    @pytest.mark.asyncio
    async def test_file_service_delete_by_hash(self):
        """Test file deletion by hash"""
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_service = FileService()
            file_service.base_upload_path = Path(temp_dir)
            
            # Create test file
            property_dir = Path(temp_dir) / "properties" / "test-property" / "images"
            property_dir.mkdir(parents=True)
            
            test_file = property_dir / "test.jpg"
            test_file.write_bytes(b"test image content")
            
            # Calculate hash
            file_hash = file_service._calculate_file_hash(test_file)
            
            # Delete file
            result = await file_service.delete_file_by_hash("test-property", file_hash)
            
            assert result == True
            assert not test_file.exists()

    def test_file_service_storage_stats(self):
        """Test storage statistics"""
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_service = FileService()
            file_service.base_upload_path = Path(temp_dir)
            
            # Create test files
            test_dir = Path(temp_dir) / "test"
            test_dir.mkdir()
            
            (test_dir / "file1.txt").write_bytes(b"content1")
            (test_dir / "file2.txt").write_bytes(b"content2")
            
            stats = file_service.get_storage_stats()
            
            assert 'total_size_bytes' in stats
            assert 'total_size_mb' in stats
            assert 'file_count' in stats
            assert stats['file_count'] >= 2
            assert stats['total_size_bytes'] >= 16  # content1 + content2

    def test_filename_security_validation(self):
        """Test filename security validations"""
        
        file_service = FileService()
        
        # Test valid filename
        try:
            file_service._validate_filename_security("normal_file.jpg")
        except:
            pytest.fail("Valid filename should not raise exception")
        
        # Test path traversal
        with pytest.raises(ValueError):
            file_service._validate_filename_security("../../../etc/passwd")
        
        # Test executable extension
        with pytest.raises(ValueError):
            file_service._validate_filename_security("malware.exe")
        
        # Test hidden file
        with pytest.raises(ValueError):
            file_service._validate_filename_security(".hidden")
        
        # Test empty filename
        with pytest.raises(ValueError):
            file_service._validate_filename_security("")

    @pytest.mark.asyncio
    async def test_image_content_validation(self):
        """Test image content validation"""
        
        file_service = FileService()
        
        # Valid image content
        image = Image.new('RGB', (100, 100), color='red')
        img_buffer = BytesIO()
        image.save(img_buffer, format='JPEG')
        valid_content = img_buffer.getvalue()
        
        try:
            await file_service._validate_image_content(valid_content)
        except:
            pytest.fail("Valid image content should not raise exception")
        
        # Invalid content
        invalid_content = b"not an image"
        
        with pytest.raises(ValueError):
            await file_service._validate_image_content(invalid_content)

class TestUploadEndpoints:
    """Test upload API endpoints"""
    
    def test_upload_images_endpoint_success(self):
        """Test successful image upload via API"""
        
        # Create test image
        image = Image.new('RGB', (400, 300), color='red')
        img_buffer = BytesIO()
        image.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        
        # Mock property service
        with patch('app.api.v1.endpoints.upload.PropertyService') as mock_service:
            mock_property = Mock()
            mock_property.fotos = []
            mock_service.return_value.get_property_by_id.return_value = mock_property
            mock_service.return_value.update_property.return_value = mock_property
            
            # Mock file service
            with patch('app.api.v1.endpoints.upload.FileService') as mock_file_service:
                mock_file_service.return_value.upload_property_files.return_value = [{
                    'filename': 'test.jpg',
                    'original_name': 'test.jpg', 
                    'type': 'image',
                    'thumbnails': {'thumb_150': 'thumb.jpg'}
                }]
                
                response = client.post(
                    "/api/v1/upload/properties/123e4567-e89b-12d3-a456-426614174000/images",
                    files={"files": ("test.jpg", img_buffer, "image/jpeg")}
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["success"] == True
                assert "uploaded_files" in data["data"]

    def test_upload_images_property_not_found(self):
        """Test upload when property doesn't exist"""
        
        with patch('app.api.v1.endpoints.upload.PropertyService') as mock_service:
            mock_service.return_value.get_property_by_id.return_value = None
            
            response = client.post(
                "/api/v1/upload/properties/123e4567-e89b-12d3-a456-426614174000/images",
                files={"files": ("test.jpg", BytesIO(b"content"), "image/jpeg")}
            )
            
            assert response.status_code == 404
            assert "Property not found" in response.json()["detail"]

    def test_upload_too_many_files(self):
        """Test upload with too many files"""
        
        files = []
        for i in range(25):  # More than limit of 20
            files.append(("files", (f"test{i}.jpg", BytesIO(b"content"), "image/jpeg")))
        
        with patch('app.api.v1.endpoints.upload.PropertyService') as mock_service:
            mock_property = Mock()
            mock_service.return_value.get_property_by_id.return_value = mock_property
            
            response = client.post(
                "/api/v1/upload/properties/123e4567-e89b-12d3-a456-426614174000/images",
                files=files
            )
            
            assert response.status_code == 400
            assert "Too many files" in response.json()["detail"]

    def test_list_property_files(self):
        """Test listing property files"""
        
        with patch('app.api.v1.endpoints.upload.PropertyService') as mock_service:
            mock_property = Mock()
            mock_property.fotos = [{'filename': 'image1.jpg'}]
            mock_property.videos = [{'filename': 'video1.mp4'}]
            mock_property.documentos = [{'filename': 'doc1.pdf'}]
            
            mock_service.return_value.get_property_by_id.return_value = mock_property
            
            response = client.get(
                "/api/v1/upload/properties/123e4567-e89b-12d3-a456-426614174000/files"
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            assert len(data["data"]["images"]) == 1
            assert len(data["data"]["videos"]) == 1
            assert len(data["data"]["documents"]) == 1

    def test_delete_property_file(self):
        """Test deleting a property file"""
        
        with patch('app.api.v1.endpoints.upload.PropertyService') as mock_service:
            mock_property = Mock()
            mock_property.fotos = [{'hash': 'test123'}]
            mock_property.videos = []
            mock_property.documentos = []
            
            mock_service.return_value.get_property_by_id.return_value = mock_property
            mock_service.return_value.update_property.return_value = mock_property
            
            with patch('app.api.v1.endpoints.upload.FileService') as mock_file_service:
                mock_file_service.return_value.delete_file_by_hash.return_value = True
                
                response = client.delete(
                    "/api/v1/upload/properties/123e4567-e89b-12d3-a456-426614174000/files/test123"
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["success"] == True

    def test_get_storage_stats(self):
        """Test storage statistics endpoint"""
        
        with patch('app.api.v1.endpoints.upload.FileService') as mock_file_service:
            mock_file_service.return_value.get_storage_stats.return_value = {
                'total_size_bytes': 1024000,
                'total_size_mb': 1.0,
                'file_count': 10
            }
            
            response = client.get("/api/v1/upload/storage/stats")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            assert "total_size_mb" in data["data"]