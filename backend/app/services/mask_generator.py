from PIL import Image, ImageDraw
import numpy as np
from typing import List, Tuple
from shapely.geometry import Polygon
import logging

logger = logging.getLogger(__name__)


class MaskGenerator:
    """Generate CAD mask PNG images for each layer"""
    
    BED_SIZE_X = 400.0  # mm
    BED_SIZE_Y = 400.0  # mm
    IMAGE_SIZE = 1024  # pixels (square image)
    
    def __init__(self):
        self.scale = self.IMAGE_SIZE / max(self.BED_SIZE_X, self.BED_SIZE_Y)
    
    def generate_mask(
        self, 
        polygons: List[Polygon], 
        output_path: str,
        show_bed: bool = False
    ) -> dict:
        """
        Generate a black and white CAD mask PNG
        
        Args:
            polygons: List of shapely Polygon objects representing the layer geometry
            output_path: Path where PNG will be saved
            show_bed: If True, show bed outline (for debugging)
            
        Returns:
            dict with image info
        """
        # Create black background
        img = Image.new('RGB', (self.IMAGE_SIZE, self.IMAGE_SIZE), color='black')
        draw = ImageDraw.Draw(img)
        
        # Debug: Log coordinate ranges
        if polygons:
            all_coords = []
            for poly in polygons:
                if isinstance(poly, Polygon) and not poly.is_empty:
                    all_coords.extend(list(poly.exterior.coords))
            if all_coords:
                x_coords = [c[0] for c in all_coords]
                y_coords = [c[1] for c in all_coords]
                logger.info(f"Polygon coordinate ranges: X[{min(x_coords):.2f}, {max(x_coords):.2f}] Y[{min(y_coords):.2f}, {max(y_coords):.2f}]")
        
        # Draw bed outline (optional, for debugging)
        if show_bed:
            bed_coords = self._mm_to_pixels([
                (0, 0),
                (self.BED_SIZE_X, 0),
                (self.BED_SIZE_X, self.BED_SIZE_Y),
                (0, self.BED_SIZE_Y)
            ])
            draw.polygon(bed_coords, outline='gray', width=2)
        
        # Draw polygons in white
        for poly in polygons:
            if isinstance(poly, Polygon) and not poly.is_empty:
                # Get exterior coordinates
                coords = list(poly.exterior.coords)
                pixel_coords = self._mm_to_pixels(coords)
                
                # Fill polygon in white
                draw.polygon(pixel_coords, fill='white', outline='white')
                
                # Draw holes (if any) in black
                for interior in poly.interiors:
                    hole_coords = list(interior.coords)
                    hole_pixels = self._mm_to_pixels(hole_coords)
                    draw.polygon(hole_pixels, fill='black', outline='black')
        
        # Save image
        img.save(output_path, 'PNG', optimize=True)
        
        return {
            'path': output_path,
            'size': self.IMAGE_SIZE,
            'format': 'PNG'
        }
    
    def _mm_to_pixels(self, coords: List[Tuple[float, float]]) -> List[Tuple[int, int]]:
        """
        Convert mm coordinates to pixel coordinates
        
        The coordinate system:
        - MM space: Model is centered on 400x400mm bed (bed center at 200,200)
        - Pixel space: (0,0) at top-left, Y down
        
        We need to map the bed so it's centered in the image:
        - Bed: (0,0) to (400,400) in mm
        - Image: (0,0) to (1024,1024) in pixels
        
        Args:
            coords: List of (x, y) tuples in mm (in bed coordinate system)
            
        Returns:
            List of (x, y) tuples in pixels
        """
        pixel_coords = []
        
        for x_mm, y_mm in coords:
            # Convert mm to pixels with proper scaling
            # The model is already positioned on the bed (0-400mm range)
            x_px = int(x_mm * self.scale)
            
            # Flip Y axis (image Y goes down, but our Y goes up)
            # Map: y_mm=0 -> y_px=1024, y_mm=400 -> y_px=0
            y_px = int(self.IMAGE_SIZE - (y_mm * self.scale))
            
            pixel_coords.append((x_px, y_px))
        
        return pixel_coords
    
    def generate_preview(
        self,
        polygons: List[Polygon],
        output_path: str,
        layer_number: int,
        z_height: float
    ) -> dict:
        """
        Generate a preview image with annotations
        
        Args:
            polygons: Layer geometry
            output_path: Save path
            layer_number: Layer index
            z_height: Z height in mm
            
        Returns:
            dict with image info
        """
        # Generate base mask
        result = self.generate_mask(polygons, output_path, show_bed=False)
        
        # Could add text annotations here if needed
        # For now, keep it simple
        
        return result
