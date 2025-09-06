from pathlib import Path
from typing import Dict, Optional
from PIL import Image, ImageOps, ImageFilter
import asyncio
import logging
import concurrent.futures

logger = logging.getLogger(__name__)

class ImageService:
    def __init__(self):
        self.thumbnail_sizes = [150, 300, 600, 800]
        self.jpeg_quality = 85
        self.webp_quality = 80
        self.max_original_width = 1920
        self.max_original_height = 1080
        
        # Thread pool for CPU-intensive image operations
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)

    async def generate_thumbnails(self, image_path: Path, property_id: str) -> Dict[str, str]:
        """Generate multiple thumbnail sizes asynchronously"""
        thumbnails = {}
        
        try:
            # Run image processing in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            thumbnails = await loop.run_in_executor(
                self.executor, self._process_image_thumbnails, image_path, property_id
            )
        except Exception as e:
            logger.error(f"Error generating thumbnails for {image_path}: {e}")
            
        return thumbnails

    def _process_image_thumbnails(self, image_path: Path, property_id: str) -> Dict[str, str]:
        """Process image thumbnails synchronously"""
        thumbnails = {}
        
        try:
            with Image.open(image_path) as img:
                # Convert and optimize image
                processed_img = self._prepare_image(img)
                
                # Generate thumbnails for each size
                for size in self.thumbnail_sizes:
                    thumb_info = self._create_thumbnail(
                        processed_img, image_path, size, property_id
                    )
                    if thumb_info:
                        thumbnails[f"thumb_{size}"] = thumb_info
                        
        except Exception as e:
            logger.error(f"Error processing image {image_path}: {e}")
            
        return thumbnails

    def _prepare_image(self, img: Image.Image) -> Image.Image:
        """Prepare image for processing (convert, orient, etc.)"""
        try:
            # Auto-orient image based on EXIF data
            img = ImageOps.exif_transpose(img)
            
            # Convert to RGB if necessary (handles RGBA, P, etc.)
            if img.mode == 'RGBA':
                # Create white background for transparency
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1])
                img = background
            elif img.mode == 'P':
                img = img.convert('RGBA')
                background = Image.new('RGB', img.size, (255, 255, 255))
                if 'transparency' in img.info:
                    transparency_mask = img.convert('RGBA').split()[-1]
                    background.paste(img, mask=transparency_mask)
                else:
                    background.paste(img)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
                
            return img
            
        except Exception as e:
            logger.error(f"Error preparing image: {e}")
            # Return original if preparation fails
            return img

    def _create_thumbnail(
        self, 
        img: Image.Image, 
        original_path: Path, 
        size: int,
        property_id: str
    ) -> Optional[str]:
        """Create single thumbnail with optimization"""
        try:
            # Create copy for thumbnail
            thumb_img = img.copy()
            
            # Calculate dimensions maintaining aspect ratio
            thumb_img.thumbnail((size, size), Image.Resampling.LANCZOS)
            
            # Apply subtle sharpening for small thumbnails
            if size <= 300:
                thumb_img = thumb_img.filter(ImageFilter.UnsharpMask(
                    radius=0.5, percent=50, threshold=3
                ))
            
            # Generate thumbnail filename and URL path
            thumb_filename = f"thumb_{size}_{original_path.stem}.jpg"
            thumb_file_path = original_path.parent / thumb_filename
            
            # Save optimized thumbnail
            thumb_img.save(
                thumb_file_path, 
                'JPEG', 
                quality=self._get_quality_for_size(size),
                optimize=True,
                progressive=True
            )
            
            # Return URL path for serving
            return f"/static/uploads/properties/{property_id}/images/{thumb_filename}"
            
        except Exception as e:
            logger.error(f"Error creating thumbnail {size}px for {original_path}: {e}")
            return None

    def _get_quality_for_size(self, size: int) -> int:
        """Get JPEG quality based on thumbnail size"""
        if size <= 150:
            return 75  # Lower quality for tiny thumbnails
        elif size <= 300:
            return 80  # Medium quality for small thumbnails
        elif size <= 600:
            return 85  # High quality for medium thumbnails
        else:
            return 90  # Highest quality for large thumbnails

    async def optimize_image_async(self, image_path: Path) -> bool:
        """Optimize original image for web asynchronously"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor, self._optimize_image_sync, image_path
            )
        except Exception as e:
            logger.error(f"Error optimizing image {image_path}: {e}")
            return False

    def _optimize_image_sync(self, image_path: Path) -> bool:
        """Optimize original image for web (synchronous)"""
        try:
            with Image.open(image_path) as img:
                # Check if optimization is needed
                needs_optimization = (
                    img.width > self.max_original_width or 
                    img.height > self.max_original_height or
                    img.mode != 'RGB'
                )
                
                if not needs_optimization:
                    return True
                
                # Prepare image
                optimized_img = self._prepare_image(img)
                
                # Resize if too large
                if (optimized_img.width > self.max_original_width or 
                    optimized_img.height > self.max_original_height):
                    
                    # Calculate new dimensions maintaining aspect ratio
                    ratio_w = self.max_original_width / optimized_img.width
                    ratio_h = self.max_original_height / optimized_img.height
                    ratio = min(ratio_w, ratio_h)
                    
                    new_width = int(optimized_img.width * ratio)
                    new_height = int(optimized_img.height * ratio)
                    
                    optimized_img = optimized_img.resize(
                        (new_width, new_height), 
                        Image.Resampling.LANCZOS
                    )
                
                # Save optimized version
                optimized_img.save(
                    image_path,
                    'JPEG',
                    quality=self.jpeg_quality,
                    optimize=True,
                    progressive=True
                )
                
                logger.info(f"Optimized image: {image_path}")
                return True
                
        except Exception as e:
            logger.error(f"Error optimizing image {image_path}: {e}")
            return False

    async def create_webp_versions(self, image_path: Path, property_id: str) -> Dict[str, str]:
        """Create WebP versions for modern browsers"""
        webp_versions = {}
        
        try:
            loop = asyncio.get_event_loop()
            webp_versions = await loop.run_in_executor(
                self.executor, self._create_webp_sync, image_path, property_id
            )
        except Exception as e:
            logger.error(f"Error creating WebP versions for {image_path}: {e}")
            
        return webp_versions

    def _create_webp_sync(self, image_path: Path, property_id: str) -> Dict[str, str]:
        """Create WebP versions synchronously"""
        webp_versions = {}
        
        try:
            with Image.open(image_path) as img:
                processed_img = self._prepare_image(img)
                
                # Create WebP versions for different sizes
                sizes = [300, 600, 800]  # Skip 150px for WebP
                
                for size in sizes:
                    webp_img = processed_img.copy()
                    webp_img.thumbnail((size, size), Image.Resampling.LANCZOS)
                    
                    webp_filename = f"thumb_{size}_{image_path.stem}.webp"
                    webp_path = image_path.parent / webp_filename
                    
                    # Save WebP with high quality
                    webp_img.save(
                        webp_path,
                        'WebP',
                        quality=self.webp_quality,
                        optimize=True,
                        method=6  # Best compression
                    )
                    
                    webp_versions[f"webp_{size}"] = f"/static/uploads/properties/{property_id}/images/{webp_filename}"
                    
        except Exception as e:
            logger.error(f"Error creating WebP versions: {e}")
            
        return webp_versions

    def get_image_info(self, image_path: Path) -> Optional[Dict[str, Any]]:
        """Get detailed image information"""
        try:
            with Image.open(image_path) as img:
                return {
                    "width": img.width,
                    "height": img.height,
                    "mode": img.mode,
                    "format": img.format,
                    "size_bytes": image_path.stat().st_size,
                    "has_transparency": img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
        except Exception as e:
            logger.error(f"Error getting image info for {image_path}: {e}")
            return None

    def validate_image_dimensions(self, image_path: Path) -> bool:
        """Validate image dimensions are reasonable"""
        try:
            with Image.open(image_path) as img:
                # Check minimum dimensions
                if img.width < 100 or img.height < 100:
                    logger.warning(f"Image too small: {img.width}x{img.height}")
                    return False
                
                # Check maximum dimensions
                if img.width > 10000 or img.height > 10000:
                    logger.warning(f"Image too large: {img.width}x{img.height}")
                    return False
                
                return True
                
        except Exception as e:
            logger.error(f"Error validating image dimensions: {e}")
            return False

    async def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, 'executor'):
            self.executor.shutdown(wait=True)
            logger.info("Image service executor shutdown")