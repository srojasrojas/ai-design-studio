"""
Logo Processor - Utilities for processing company logos.

Handles:
- Logo loading and validation
- Background detection and removal
- Color palette extraction
- Quality enhancement (antialiasing, edge smoothing)
"""
import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field
from collections import Counter

try:
    from PIL import Image, ImageFilter, ImageEnhance, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False


@dataclass
class LogoAnalysis:
    """Results from analyzing a logo image."""
    original_path: str
    processed_path: Optional[str] = None
    
    # Image properties
    width: int = 0
    height: int = 0
    format: str = ""
    has_transparency: bool = False
    
    # Background analysis
    needs_background_removal: bool = False
    background_color: Optional[str] = None
    background_uniformity: float = 0.0  # 0-1, how uniform the background is
    
    # Quality analysis
    needs_quality_enhancement: bool = False
    has_jagged_edges: bool = False
    is_low_resolution: bool = False
    
    # Extracted colors
    dominant_colors: list[str] = field(default_factory=list)
    color_palette: list[str] = field(default_factory=list)  # Top 5 colors
    
    # Recommendations
    recommendations: list[str] = field(default_factory=list)


class LogoProcessor:
    """
    Processes company logos for use in banner generation.
    
    Features:
    - Validates logo files
    - Analyzes if background removal is needed
    - Extracts color palette for brand consistency
    - Applies quality enhancements (antialiasing, edge smoothing)
    """
    
    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.tiff'}
    MIN_RECOMMENDED_SIZE = 200  # Minimum dimension for good quality
    MAX_RECOMMENDED_SIZE = 2000  # Max dimension before optimization
    
    def __init__(self, output_dir: str = "output/logos"):
        if not PIL_AVAILABLE:
            raise ImportError(
                "PIL/Pillow is required for logo processing. "
                "Install with: pip install Pillow"
            )
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def load_and_analyze(self, logo_path: str) -> LogoAnalysis:
        """
        Load a logo file and perform comprehensive analysis.
        
        Args:
            logo_path: Path to the logo image file
            
        Returns:
            LogoAnalysis with all detected properties and recommendations
        """
        path = Path(logo_path)
        
        # Validate file exists
        if not path.exists():
            raise FileNotFoundError(f"Logo file not found: {logo_path}")
        
        # Validate format
        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported format: {path.suffix}. "
                f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
            )
        
        # Load image
        img = Image.open(logo_path)
        
        # Initialize analysis
        analysis = LogoAnalysis(
            original_path=str(path.absolute()),
            width=img.width,
            height=img.height,
            format=img.format or path.suffix.upper().replace('.', ''),
            has_transparency=img.mode in ('RGBA', 'LA', 'PA') or 'transparency' in img.info
        )
        
        # Analyze background
        self._analyze_background(img, analysis)
        
        # Analyze quality
        self._analyze_quality(img, analysis)
        
        # Extract color palette
        self._extract_color_palette(img, analysis)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def process_logo(
        self, 
        logo_path: str,
        remove_background: bool = False,
        enhance_quality: bool = False,
        target_size: Optional[tuple[int, int]] = None
    ) -> LogoAnalysis:
        """
        Process a logo with optional enhancements.
        
        Args:
            logo_path: Path to the logo image
            remove_background: Whether to attempt background removal
            enhance_quality: Whether to apply quality enhancements
            target_size: Optional (width, height) to resize to
            
        Returns:
            LogoAnalysis with processed_path if modifications were made
        """
        # First analyze
        analysis = self.load_and_analyze(logo_path)
        
        # Load image for processing
        img = Image.open(logo_path)
        modified = False
        
        # Auto-detect if enhancements needed
        if remove_background is None:
            remove_background = analysis.needs_background_removal
        if enhance_quality is None:
            enhance_quality = analysis.needs_quality_enhancement
        
        # Apply background removal if requested and needed
        if remove_background and analysis.needs_background_removal:
            img = self._remove_background(img, analysis.background_color)
            modified = True
            analysis.has_transparency = True
        
        # Apply quality enhancements
        if enhance_quality:
            if analysis.has_jagged_edges:
                img = self._apply_antialiasing(img)
                modified = True
            if analysis.is_low_resolution and target_size:
                img = self._upscale_with_smoothing(img, target_size)
                modified = True
        
        # Resize if requested
        if target_size and (img.width != target_size[0] or img.height != target_size[1]):
            img = self._resize_logo(img, target_size)
            modified = True
        
        # Save processed image if modified
        if modified:
            original_name = Path(logo_path).stem
            output_path = Path(self.output_dir) / f"{original_name}_processed.png"
            img.save(output_path, "PNG", optimize=True)
            analysis.processed_path = str(output_path)
        
        return analysis
    
    def _analyze_background(self, img: Image.Image, analysis: LogoAnalysis) -> None:
        """Analyze if the logo has a removable background."""
        # Convert to RGBA for analysis
        if img.mode != 'RGBA':
            img_rgba = img.convert('RGBA')
        else:
            img_rgba = img
        
        # Already has transparency? Probably no background removal needed
        if analysis.has_transparency:
            # Check if transparency is actually used
            alpha = img_rgba.getchannel('A')
            alpha_values = list(alpha.getdata())
            transparent_pixels = sum(1 for a in alpha_values if a < 255)
            
            if transparent_pixels > len(alpha_values) * 0.01:  # >1% transparent
                analysis.needs_background_removal = False
                return
        
        # Sample corners to detect background color
        width, height = img.width, img.height
        sample_size = max(5, min(width, height) // 20)
        
        corners = [
            (0, 0, sample_size, sample_size),  # Top-left
            (width - sample_size, 0, width, sample_size),  # Top-right
            (0, height - sample_size, sample_size, height),  # Bottom-left
            (width - sample_size, height - sample_size, width, height),  # Bottom-right
        ]
        
        corner_colors = []
        for box in corners:
            corner = img_rgba.crop(box)
            colors = list(corner.getdata())
            # Get most common color in corner
            color_count = Counter(colors)
            most_common = color_count.most_common(1)[0][0]
            corner_colors.append(most_common)
        
        # Check if corners have similar colors (indicating uniform background)
        if self._colors_are_similar(corner_colors):
            avg_color = self._average_color(corner_colors)
            analysis.background_color = self._rgb_to_hex(avg_color[:3])
            
            # Calculate background uniformity
            uniformity = self._calculate_background_uniformity(img_rgba, avg_color)
            analysis.background_uniformity = uniformity
            
            # Need removal if background is uniform and not transparent
            analysis.needs_background_removal = (
                uniformity > 0.8 and 
                not analysis.has_transparency and
                not self._is_white_or_transparent(avg_color)
            )
        else:
            analysis.needs_background_removal = False
    
    def _analyze_quality(self, img: Image.Image, analysis: LogoAnalysis) -> None:
        """Analyze image quality and detect issues."""
        # Check resolution
        min_dim = min(img.width, img.height)
        analysis.is_low_resolution = min_dim < self.MIN_RECOMMENDED_SIZE
        
        # Detect jagged edges using edge detection
        if NUMPY_AVAILABLE:
            analysis.has_jagged_edges = self._detect_jagged_edges(img)
        else:
            # Without numpy, assume small images might have jagged edges
            analysis.has_jagged_edges = min_dim < 100
        
        # Overall quality assessment
        analysis.needs_quality_enhancement = (
            analysis.is_low_resolution or 
            analysis.has_jagged_edges
        )
    
    def _extract_color_palette(self, img: Image.Image, analysis: LogoAnalysis) -> None:
        """Extract dominant colors from the logo."""
        # Convert to RGB for color analysis
        if img.mode == 'RGBA':
            # Create white background for transparent images
            bg = Image.new('RGB', img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[3])
            img_rgb = bg
        elif img.mode != 'RGB':
            img_rgb = img.convert('RGB')
        else:
            img_rgb = img
        
        # Reduce colors for analysis
        small = img_rgb.resize((100, 100), Image.Resampling.LANCZOS)
        quantized = small.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
        palette = quantized.getpalette()
        
        # Extract colors from palette
        colors_with_count = []
        histogram = quantized.histogram()
        
        for i in range(16):
            count = histogram[i]
            if count > 0:
                r = palette[i * 3]
                g = palette[i * 3 + 1]
                b = palette[i * 3 + 2]
                hex_color = self._rgb_to_hex((r, g, b))
                colors_with_count.append((hex_color, count))
        
        # Sort by frequency
        colors_with_count.sort(key=lambda x: x[1], reverse=True)
        
        # Filter out near-white and near-black (likely background/text)
        filtered_colors = []
        for hex_color, count in colors_with_count:
            r, g, b = self._hex_to_rgb(hex_color)
            # Skip very light colors (likely background)
            if r > 240 and g > 240 and b > 240:
                continue
            # Skip very dark colors (likely text/outlines)
            if r < 15 and g < 15 and b < 15:
                continue
            filtered_colors.append(hex_color)
        
        # Take top 5 colors for palette
        analysis.color_palette = filtered_colors[:5]
        
        # Dominant colors are top 2-3 most frequent
        analysis.dominant_colors = filtered_colors[:3] if filtered_colors else colors_with_count[:3]
    
    def _generate_recommendations(self, analysis: LogoAnalysis) -> None:
        """Generate actionable recommendations based on analysis."""
        recommendations = []
        
        if analysis.is_low_resolution:
            recommendations.append(
                f"⚠️ Resolución baja ({analysis.width}x{analysis.height}). "
                f"Recomendado mínimo {self.MIN_RECOMMENDED_SIZE}px en dimensión menor."
            )
        
        if analysis.needs_background_removal:
            recommendations.append(
                f"🎨 Se detectó fondo uniforme ({analysis.background_color}). "
                "Se recomienda remover para mejor integración."
            )
        
        if analysis.has_jagged_edges:
            recommendations.append(
                "🔲 Se detectaron bordes irregulares. "
                "Se aplicará antialiasing para suavizar."
            )
        
        if not analysis.has_transparency and analysis.format.upper() != 'PNG':
            recommendations.append(
                "💡 Considera usar formato PNG con transparencia para mejor versatilidad."
            )
        
        if analysis.dominant_colors:
            colors_str = ", ".join(analysis.dominant_colors[:3])
            recommendations.append(
                f"🎨 Colores dominantes extraídos: {colors_str}. "
                "Se usarán para consistencia en el banner."
            )
        
        analysis.recommendations = recommendations
    
    def _remove_background(
        self, 
        img: Image.Image, 
        bg_color: Optional[str],
        tolerance: int = 30
    ) -> Image.Image:
        """Remove uniform background color from image."""
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        if bg_color:
            target_rgb = self._hex_to_rgb(bg_color)
        else:
            # Default to white
            target_rgb = (255, 255, 255)
        
        # Get image data
        data = img.getdata()
        new_data = []
        
        for pixel in data:
            r, g, b, a = pixel
            # Calculate color distance
            distance = (
                abs(r - target_rgb[0]) + 
                abs(g - target_rgb[1]) + 
                abs(b - target_rgb[2])
            )
            
            if distance < tolerance * 3:
                # Make transparent
                new_data.append((r, g, b, 0))
            else:
                new_data.append(pixel)
        
        img.putdata(new_data)
        return img
    
    def _apply_antialiasing(self, img: Image.Image) -> Image.Image:
        """Apply antialiasing to smooth jagged edges."""
        # Upscale, smooth, then downscale
        original_size = img.size
        
        # Upscale by 2x
        upscaled = img.resize(
            (img.width * 2, img.height * 2), 
            Image.Resampling.LANCZOS
        )
        
        # Apply slight blur to smooth edges
        smoothed = upscaled.filter(ImageFilter.SMOOTH)
        
        # Downscale back with high-quality resampling
        result = smoothed.resize(original_size, Image.Resampling.LANCZOS)
        
        return result
    
    def _upscale_with_smoothing(
        self, 
        img: Image.Image, 
        target_size: tuple[int, int]
    ) -> Image.Image:
        """Upscale image with quality enhancement."""
        # Use LANCZOS for best quality
        upscaled = img.resize(target_size, Image.Resampling.LANCZOS)
        
        # Sharpen slightly to counteract blur from upscaling
        enhancer = ImageEnhance.Sharpness(upscaled)
        sharpened = enhancer.enhance(1.2)
        
        return sharpened
    
    def _resize_logo(
        self, 
        img: Image.Image, 
        target_size: tuple[int, int],
        maintain_aspect: bool = True
    ) -> Image.Image:
        """Resize logo maintaining aspect ratio."""
        if maintain_aspect:
            img.thumbnail(target_size, Image.Resampling.LANCZOS)
            
            # Create new image with exact target size (centered)
            result = Image.new('RGBA', target_size, (0, 0, 0, 0))
            offset = (
                (target_size[0] - img.width) // 2,
                (target_size[1] - img.height) // 2
            )
            result.paste(img, offset)
            return result
        else:
            return img.resize(target_size, Image.Resampling.LANCZOS)
    
    def _detect_jagged_edges(self, img: Image.Image) -> bool:
        """Detect if image has jagged/aliased edges using numpy."""
        if not NUMPY_AVAILABLE:
            return False
        
        # Convert to grayscale
        if img.mode != 'L':
            gray = img.convert('L')
        else:
            gray = img
        
        # Get edge pixels
        arr = np.array(gray)
        
        # Simple edge detection using gradient
        gx = np.abs(np.diff(arr, axis=1))
        gy = np.abs(np.diff(arr, axis=0))
        
        # High gradient values at small scale indicate jagged edges
        threshold = 50
        edge_pixels = np.sum(gx > threshold) + np.sum(gy > threshold)
        total_pixels = arr.size
        
        # If many high-contrast edges, likely has aliasing issues
        edge_ratio = edge_pixels / total_pixels
        
        # Small images with many edges are likely jagged
        return edge_ratio > 0.1 and min(img.width, img.height) < 200
    
    def _colors_are_similar(
        self, 
        colors: list[tuple], 
        tolerance: int = 30
    ) -> bool:
        """Check if a list of colors are similar to each other."""
        if len(colors) < 2:
            return True
        
        base = colors[0][:3]  # Use first color as reference
        
        for color in colors[1:]:
            rgb = color[:3]
            distance = sum(abs(a - b) for a, b in zip(base, rgb))
            if distance > tolerance * 3:
                return False
        return True
    
    def _average_color(self, colors: list[tuple]) -> tuple:
        """Calculate average color from a list of colors."""
        if not colors:
            return (255, 255, 255, 255)
        
        r = sum(c[0] for c in colors) // len(colors)
        g = sum(c[1] for c in colors) // len(colors)
        b = sum(c[2] for c in colors) // len(colors)
        a = sum(c[3] if len(c) > 3 else 255 for c in colors) // len(colors)
        
        return (r, g, b, a)
    
    def _calculate_background_uniformity(
        self, 
        img: Image.Image, 
        bg_color: tuple
    ) -> float:
        """Calculate how uniform the background is (0-1)."""
        width, height = img.width, img.height
        
        # Sample edges of the image
        edge_pixels = []
        
        # Top and bottom edges
        for x in range(0, width, max(1, width // 50)):
            edge_pixels.append(img.getpixel((x, 0)))
            edge_pixels.append(img.getpixel((x, height - 1)))
        
        # Left and right edges
        for y in range(0, height, max(1, height // 50)):
            edge_pixels.append(img.getpixel((0, y)))
            edge_pixels.append(img.getpixel((width - 1, y)))
        
        # Count pixels similar to background color
        tolerance = 30
        matching = 0
        
        for pixel in edge_pixels:
            distance = sum(abs(a - b) for a, b in zip(pixel[:3], bg_color[:3]))
            if distance < tolerance * 3:
                matching += 1
        
        return matching / len(edge_pixels) if edge_pixels else 0
    
    def _is_white_or_transparent(self, color: tuple) -> bool:
        """Check if color is white or nearly white (common for web logos)."""
        r, g, b = color[:3]
        a = color[3] if len(color) > 3 else 255
        
        # Transparent
        if a < 128:
            return True
        
        # Near white
        return r > 245 and g > 245 and b > 245
    
    @staticmethod
    def _rgb_to_hex(rgb: tuple) -> str:
        """Convert RGB tuple to hex string."""
        return "#{:02x}{:02x}{:02x}".format(rgb[0], rgb[1], rgb[2]).upper()
    
    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple:
        """Convert hex string to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def compose_logo_on_banner(
        self,
        banner_path: str,
        logo_path: str,
        position: str = "top-left",
        scale_percent: int = 15,
        margin_percent: int = 3,
        output_path: Optional[str] = None
    ) -> str:
        """
        Compose a logo onto a banner image.
        
        Args:
            banner_path: Path to the banner image
            logo_path: Path to the logo (preferably with transparency)
            position: Where to place logo - 'top-left', 'top-right', 
                     'bottom-left', 'bottom-right', 'top-center', 'bottom-center'
            scale_percent: Logo width as percentage of banner width (5-40)
            margin_percent: Margin from edges as percentage (1-10)
            output_path: Where to save the result (default: banner_with_logo.png)
            
        Returns:
            Path to the composed image
        """
        # Load banner
        banner = Image.open(banner_path)
        if banner.mode != 'RGBA':
            banner = banner.convert('RGBA')
        
        # Load logo
        logo = Image.open(logo_path)
        if logo.mode != 'RGBA':
            logo = logo.convert('RGBA')
        
        banner_width, banner_height = banner.size
        
        # Calculate logo size
        target_logo_width = int(banner_width * scale_percent / 100)
        logo_aspect = logo.height / logo.width
        target_logo_height = int(target_logo_width * logo_aspect)
        
        # Resize logo
        logo_resized = logo.resize(
            (target_logo_width, target_logo_height),
            Image.Resampling.LANCZOS
        )
        
        # Calculate margins
        margin_x = int(banner_width * margin_percent / 100)
        margin_y = int(banner_height * margin_percent / 100)
        
        # Calculate position
        if position == "top-left":
            x, y = margin_x, margin_y
        elif position == "top-right":
            x = banner_width - target_logo_width - margin_x
            y = margin_y
        elif position == "bottom-left":
            x = margin_x
            y = banner_height - target_logo_height - margin_y
        elif position == "bottom-right":
            x = banner_width - target_logo_width - margin_x
            y = banner_height - target_logo_height - margin_y
        elif position == "top-center":
            x = (banner_width - target_logo_width) // 2
            y = margin_y
        elif position == "bottom-center":
            x = (banner_width - target_logo_width) // 2
            y = banner_height - target_logo_height - margin_y
        else:
            # Default to top-left
            x, y = margin_x, margin_y
        
        # Composite logo onto banner
        banner.paste(logo_resized, (x, y), logo_resized)
        
        # Determine output path
        if output_path is None:
            banner_stem = Path(banner_path).stem
            output_path = str(Path(self.output_dir) / f"{banner_stem}_with_logo.png")
        
        # Save result
        banner.save(output_path, "PNG", optimize=True)
        
        return output_path


def get_logo_colors_for_prompt(analysis: LogoAnalysis) -> str:
    """
    Generate a color instruction string for the prompt builder.
    
    Args:
        analysis: LogoAnalysis result
        
    Returns:
        String to include in prompt for color consistency
    """
    if not analysis.dominant_colors:
        return ""
    
    colors = analysis.dominant_colors[:3]
    colors_str = ", ".join(colors)
    
    return (
        f"IMPORTANTE - Paleta de colores del logo de la empresa: {colors_str}. "
        f"El banner debe mantener consistencia visual con estos colores corporativos."
    )
