#!/usr/bin/env python3
"""
Artwork utilities - Unified tool for batch converting, color extraction, and montage creation.
Supports Windows/Linux/macOS via WSL, native bash, etc.
"""

import argparse
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from shutil import which
from typing import List, Tuple, Optional, Set, Dict
import json

# Optional imports
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


class ArtworkConfig:
    """Configuration for artwork operations"""

    def __init__(self):
        self.inkscape_paths = [
            r"C:\Program Files\Inkscape\bin\inkscape.com",
            r"C:\Program Files\Inkscape\bin\inkscape.exe",
            r"C:\Program Files (x86)\Inkscape\bin\inkscape.com",
            r"C:\Program Files (x86)\Inkscape\bin\inkscape.exe",
            os.path.expanduser(r"~\scoop\apps\inkscape\current\bin\inkscape.exe"),
            "/usr/bin/inkscape",
            "/usr/local/bin/inkscape",
            "/opt/inkscape/bin/inkscape",
        ]
        self.valid_input_formats = ["svg", "pdf", "eps", "emf", "wmf", "ps", "ai", "cdr"]
        self.valid_output_formats = ["svg", "png", "tiff", "jpg", "webp", "pdf", "eps", "emf", "wmf", "ps", "cdr"]
        self.dpi_default = 300


class InkscapeConverter:
    """Handles Inkscape vector file conversions"""

    def __init__(self, config: ArtworkConfig):
        self.config = config
        self.inkscape_path = self._find_inkscape()
        self.version = self._get_version() if self.inkscape_path else None

    def _find_inkscape(self) -> Optional[str]:
        """Find Inkscape installation cross-platform"""
        # Try using 'which' first for Unix-like systems
        which_result = which("inkscape")
        if which_result:
            return which_result

        # Check predefined paths
        for path in self.config.inkscape_paths:
            if Path(path).exists():
                return path

        return None

    def _get_version(self) -> Optional[str]:
        """Get Inkscape version"""
        try:
            result = subprocess.run(
                [self.inkscape_path, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip()
        except Exception:
            return None

    def convert_file(self, input_file: Path, output_file: Path, dpi: int = 300) -> bool:
        """Convert a single file using Inkscape"""
        if not self.inkscape_path:
            print("ERROR: Inkscape not found. Please install Inkscape.")
            return False

        try:
            cmd = [
                self.inkscape_path,
                f"--export-filename={output_file}",
                f"--export-dpi={dpi}",
                str(input_file)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                print(f"ERROR converting {input_file}: {result.stderr}")
                return False
            return True
        except subprocess.TimeoutExpired:
            print(f"ERROR: Timeout converting {input_file}")
            return False
        except Exception as e:
            print(f"ERROR converting {input_file}: {e}")
            return False

    def batch_convert(
        self,
        source_dir: Path,
        source_format: str,
        output_format: str,
        output_dir: Optional[Path] = None,
        dpi: int = 300,
        recursive: bool = True
    ) -> Tuple[int, int]:
        """Batch convert files. Returns (successful, total)"""
        if source_format == output_format:
            print("ERROR: Source and output formats are the same.")
            return 0, 0

        if source_format not in self.config.valid_input_formats:
            print(f"ERROR: Invalid source format '{source_format}'")
            return 0, 0

        if output_format not in self.config.valid_output_formats:
            print(f"ERROR: Invalid output format '{output_format}'")
            return 0, 0

        # Find files
        pattern = f"**/*.{source_format}" if recursive else f"*.{source_format}"
        files = list(source_dir.glob(pattern))

        if not files:
            print(f"No files found matching *.{source_format}")
            return 0, 0

        # Setup output directory
        if output_dir is None:
            output_dir = source_dir / "out"
        output_dir.mkdir(parents=True, exist_ok=True)

        print(f"Found {len(files)} file(s) to convert")
        print(f"Inkscape: {self.version}")
        print()

        successful = 0
        for i, input_file in enumerate(files, 1):
            # Preserve directory structure
            rel_path = input_file.relative_to(source_dir)
            output_file = output_dir / rel_path.with_suffix(f".{output_format}")
            output_file.parent.mkdir(parents=True, exist_ok=True)

            print(f"[{i}/{len(files)}] Converting {input_file.name}...", end=" ")
            if self.convert_file(input_file, output_file, dpi):
                print("✓")
                successful += 1
            else:
                print("✗")

        print(f"\nCompleted: {successful}/{len(files)} files converted")
        return successful, len(files)


class ColorExtractor:
    """Extract colors from SVG files"""

    @staticmethod
    def hex_to_rgb(hex_color: str) -> str:
        """Convert hex color to RGB format"""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            return None
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return f"{r},{g},{b}"
        except ValueError:
            return None

    @staticmethod
    def extract_from_file(svg_file: Path) -> Set[str]:
        """Extract all hex colors from an SVG file"""
        colors = set()
        try:
            with open(svg_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                # Match hex colors
                hex_matches = re.findall(r'#[0-9a-fA-F]{6}', content)
                for hex_color in hex_matches:
                    rgb = ColorExtractor.hex_to_rgb(hex_color)
                    if rgb:
                        colors.add(rgb)
        except Exception as e:
            print(f"ERROR reading {svg_file}: {e}")

        return colors

    @staticmethod
    def extract_batch(
        search_dir: Path,
        recursive: bool = True,
        output_file: Optional[Path] = None,
        as_hex: bool = False
    ) -> Set[str]:
        """Extract colors from all SVG files in directory"""
        pattern = "**/*.svg" if recursive else "*.svg"
        svg_files = list(search_dir.glob(pattern))

        if not svg_files:
            print(f"No SVG files found in {search_dir}")
            return set()

        all_colors = set()
        print(f"Scanning {len(svg_files)} SVG file(s)...")

        for svg_file in svg_files:
            colors = ColorExtractor.extract_from_file(svg_file)
            all_colors.update(colors)

        # Sort for display
        sorted_colors = sorted(all_colors)

        print(f"Found {len(sorted_colors)} unique color(s):\n")
        for color in sorted_colors:
            if as_hex:
                r, g, b = map(int, color.split(','))
                hex_color = f"#{r:02x}{g:02x}{b:02x}"
                print(f"  {hex_color} ({color})")
            else:
                print(f"  {color}")

        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    for color in sorted_colors:
                        f.write(f"{color}\n")
                print(f"\nColors saved to {output_file}")
            except Exception as e:
                print(f"ERROR saving colors: {e}")

        return set(sorted_colors)


class Montage:
    """Create image contact sheets"""

    @staticmethod
    def create(
        image_dir: Path,
        output_file: Path,
        pattern: str = "*.png",
        tile: str = "3x4",
        geometry: str = "500x500+4+4>",
        label: bool = True,
        pointsize: int = 16,
        background: str = "#ffffff",
        foreground: str = "#000000",
        auto_orient: bool = True,
        recursive: bool = False
    ) -> bool:
        """Create a montage using ImageMagick"""

        # Find montage command
        montage_cmd = which("montage")
        if not montage_cmd:
            print("ERROR: ImageMagick 'montage' not found. Please install ImageMagick.")
            return False

        # Find images
        if recursive:
            search_pattern = f"**/{pattern}"
        else:
            search_pattern = pattern

        images = list(image_dir.glob(search_pattern))
        if not images:
            print(f"No images found matching {pattern}")
            return False

        images = sorted(images)  # Sort for consistent ordering

        print(f"Creating montage from {len(images)} image(s)...")

        cmd = [montage_cmd]
        if label:
            cmd.append("-label")
            cmd.append("%f")

        cmd.extend([
            "-pointsize", str(pointsize),
            "-background", background,
            "-fill", foreground,
            "-tile", tile,
            "-geometry", geometry,
        ])

        if auto_orient:
            cmd.append("-auto-orient")

        # Add all images
        cmd.extend([str(img) for img in images])
        cmd.append(str(output_file))

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode != 0:
                print(f"ERROR: {result.stderr}")
                return False
            print(f"Montage created: {output_file}")
            return True
        except subprocess.TimeoutExpired:
            print("ERROR: Montage creation timed out")
            return False
        except Exception as e:
            print(f"ERROR: {e}")
            return False


class PaletteGenerator:
    """Generate color palettes from images and SVG files"""

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """Convert hex to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    @staticmethod
    def _rgb_to_hex(r: int, g: int, b: int) -> str:
        """Convert RGB to hex"""
        return f"#{r:02x}{g:02x}{b:02x}"

    @staticmethod
    def _get_dominant_colors_from_image(image_path: Path, num_colors: int = 5) -> List[str]:
        """Extract dominant colors from image using PIL"""
        if not HAS_PIL:
            print("WARNING: PIL not installed. Install with: pip install Pillow")
            return []

        try:
            img = Image.open(image_path).convert('RGB')
            # Resize for faster processing
            img.thumbnail((100, 100))
            pixels = list(img.getdata())

            # Count color frequency
            color_counts = Counter(pixels)
            dominant = color_counts.most_common(num_colors)

            return [PaletteGenerator._rgb_to_hex(r, g, b) for r, g, b in [c[0] for c in dominant]]
        except Exception as e:
            print(f"ERROR processing {image_path}: {e}")
            return []

    @staticmethod
    def _get_colors_from_svg(svg_path: Path) -> Set[str]:
        """Extract all hex colors from SVG"""
        colors = set()
        try:
            with open(svg_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                hex_matches = re.findall(r'#[0-9a-fA-F]{6}', content)
                colors.update(hex_matches)
        except Exception as e:
            print(f"ERROR reading {svg_path}: {e}")
        return colors

    @staticmethod
    def generate_from_images(
        image_dir: Path,
        num_colors: int = 5,
        output_file: Optional[Path] = None,
        format: str = "json",
        recursive: bool = True
    ) -> Dict:
        """Extract dominant colors from images"""
        if not HAS_PIL:
            print("ERROR: PIL required. Install with: pip install Pillow")
            return {}

        pattern = "**/*.{png,jpg,jpeg}" if recursive else "*.{png,jpg,jpeg}"
        images = list(image_dir.glob(pattern)) + list(image_dir.glob(pattern.replace('.', '.').upper()))

        if not images:
            print(f"No images found in {image_dir}")
            return {}

        print(f"Analyzing {len(images)} image(s) for dominant colors...")

        all_palettes = {}
        all_colors = []

        for img_path in sorted(images):
            colors = PaletteGenerator._get_dominant_colors_from_image(img_path, num_colors)
            if colors:
                all_palettes[img_path.name] = colors
                all_colors.extend(colors)

        result = {
            "images_analyzed": len(all_palettes),
            "palettes": all_palettes,
            "overall_dominant": list(dict.fromkeys(all_colors))[:num_colors]  # Unique, ordered
        }

        # Display results
        print(f"\nOverall dominant colors:")
        for color in result["overall_dominant"]:
            print(f"  {color}")

        # Save if requested
        if output_file:
            PaletteGenerator._save_palette(result, output_file, format)

        return result

    @staticmethod
    def generate_from_svg(
        svg_dir: Path,
        output_file: Optional[Path] = None,
        format: str = "json",
        recursive: bool = True
    ) -> Set[str]:
        """Extract all colors from SVG files"""
        pattern = "**/*.svg" if recursive else "*.svg"
        svg_files = list(svg_dir.glob(pattern))

        if not svg_files:
            print(f"No SVG files found in {svg_dir}")
            return set()

        print(f"Analyzing {len(svg_files)} SVG file(s) for colors...")

        all_colors = set()
        for svg_file in svg_files:
            colors = PaletteGenerator._get_colors_from_svg(svg_file)
            all_colors.update(colors)

        sorted_colors = sorted(all_colors)
        print(f"\nFound {len(sorted_colors)} unique color(s):")
        for color in sorted_colors:
            print(f"  {color}")

        if output_file:
            palette_dict = {
                "colors_found": len(sorted_colors),
                "colors": sorted_colors
            }
            PaletteGenerator._save_palette(palette_dict, output_file, format)

        return all_colors

    @staticmethod
    def _save_palette(palette: Dict, output_file: Path, format: str = "json"):
        """Save palette in various formats"""
        try:
            if format == "json":
                with open(output_file, 'w') as f:
                    json.dump(palette, f, indent=2)

            elif format == "css":
                with open(output_file, 'w') as f:
                    f.write(":root {\n")
                    if "overall_dominant" in palette:
                        for i, color in enumerate(palette["overall_dominant"]):
                            f.write(f"  --color-{i+1}: {color};\n")
                    elif "colors" in palette:
                        for i, color in enumerate(palette["colors"][:10]):
                            f.write(f"  --color-{i+1}: {color};\n")
                    f.write("}\n")

            elif format == "palette":
                with open(output_file, 'w') as f:
                    if "overall_dominant" in palette:
                        colors = palette["overall_dominant"]
                    elif "colors" in palette:
                        colors = palette["colors"]
                    else:
                        colors = []
                    for color in colors:
                        r, g, b = PaletteGenerator._hex_to_rgb(color)
                        f.write(f"{r:3d} {g:3d} {b:3d}\n")

            print(f"Palette saved to {output_file}")
        except Exception as e:
            print(f"ERROR saving palette: {e}")


class SVGOptimizer:
    """Optimize SVG files"""

    @staticmethod
    def optimize_file(svg_path: Path, output_path: Optional[Path] = None) -> bool:
        """Optimize a single SVG file"""
        if output_path is None:
            output_path = svg_path.with_stem(svg_path.stem + ".opt")

        # Try svgo first
        svgo_cmd = which("svgo")
        if svgo_cmd:
            return SVGOptimizer._optimize_with_svgo(svg_path, output_path, svgo_cmd)

        # Try scour
        scour_cmd = which("scour")
        if scour_cmd:
            return SVGOptimizer._optimize_with_scour(svg_path, output_path, scour_cmd)

        # Fallback to basic Python optimization
        return SVGOptimizer._optimize_basic(svg_path, output_path)

    @staticmethod
    def _optimize_with_svgo(svg_path: Path, output_path: Path, svgo_cmd: str) -> bool:
        """Use svgo for optimization"""
        try:
            cmd = [svgo_cmd, str(svg_path), "--output", str(output_path)]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return True
            else:
                print(f"svgo error: {result.stderr}")
                return False
        except Exception as e:
            print(f"ERROR with svgo: {e}")
            return False

    @staticmethod
    def _optimize_with_scour(svg_path: Path, output_path: Path, scour_cmd: str) -> bool:
        """Use scour for optimization"""
        try:
            cmd = [
                scour_cmd,
                "-i", str(svg_path),
                "-o", str(output_path),
                "--remove-metadata",
                "--remove-descriptive-elements",
                "--enable-viewboxing",
                "--enable-id-stripping"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return True
            else:
                print(f"scour error: {result.stderr}")
                return False
        except Exception as e:
            print(f"ERROR with scour: {e}")
            return False

    @staticmethod
    def _optimize_basic(svg_path: Path, output_path: Path) -> bool:
        """Basic Python-based SVG optimization"""
        try:
            with open(svg_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Remove comments
            content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)

            # Remove extra whitespace between tags
            content = re.sub(r'>\s+<', '><', content)

            # Remove unnecessary attributes
            content = re.sub(r'\s+id="[^"]*"', '', content)
            content = re.sub(r'\s+class="[^"]*"', '', content)

            # Minify style tags
            content = re.sub(r'\s+', ' ', content)

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)

            orig_size = svg_path.stat().st_size
            opt_size = output_path.stat().st_size
            reduction = ((orig_size - opt_size) / orig_size * 100) if orig_size > 0 else 0

            print(f"  {svg_path.name}: {orig_size} → {opt_size} bytes ({reduction:.1f}% reduction)")
            return True

        except Exception as e:
            print(f"ERROR optimizing {svg_path}: {e}")
            return False

    @staticmethod
    def batch_optimize(
        svg_dir: Path,
        output_dir: Optional[Path] = None,
        recursive: bool = True,
        in_place: bool = False
    ) -> Tuple[int, int]:
        """Batch optimize SVG files. Returns (successful, total)"""

        pattern = "**/*.svg" if recursive else "*.svg"
        svg_files = list(svg_dir.glob(pattern))

        if not svg_files:
            print(f"No SVG files found in {svg_dir}")
            return 0, 0

        if output_dir and not in_place:
            output_dir.mkdir(parents=True, exist_ok=True)

        print(f"Optimizing {len(svg_files)} SVG file(s)...")
        print("(Using svgo if available, else scour, else basic optimization)\n")

        successful = 0
        for svg_file in sorted(svg_files):
            if in_place:
                output_file = svg_file
            elif output_dir:
                rel_path = svg_file.relative_to(svg_dir)
                output_file = output_dir / rel_path
                output_file.parent.mkdir(parents=True, exist_ok=True)
            else:
                output_file = svg_file.with_stem(svg_file.stem + ".opt")

            if SVGOptimizer.optimize_file(svg_file, output_file):
                successful += 1

        print(f"\nCompleted: {successful}/{len(svg_files)} files optimized")
        return successful, len(svg_files)


class StyleGuide:
    """Generate artwork style guides"""

    @staticmethod
    def analyze_svg(svg_path: Path) -> Dict:
        """Extract style information from SVG"""
        info = {
            "file": svg_path.name,
            "colors": set(),
            "fonts": set(),
            "dimensions": None,
            "elements": {}
        }

        try:
            tree = ET.parse(svg_path)
            root = tree.getroot()

            # Handle namespaces
            ns = {'svg': 'http://www.w3.org/2000/svg'}

            # Get dimensions
            width = root.get('width')
            height = root.get('height')
            viewBox = root.get('viewBox')
            if viewBox:
                info["dimensions"] = viewBox
            elif width and height:
                info["dimensions"] = f"{width}x{height}"

            # Extract colors
            for elem in root.iter():
                # Check fill and stroke attributes
                fill = elem.get('fill', '')
                stroke = elem.get('stroke', '')
                style = elem.get('style', '')

                for color_str in [fill, stroke, style]:
                    hex_colors = re.findall(r'#[0-9a-fA-F]{6}', color_str)
                    info["colors"].update(hex_colors)

                # Count element types
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                info["elements"][tag] = info["elements"].get(tag, 0) + 1

            # Extract fonts
            for elem in root.iter():
                font_family = elem.get('font-family')
                style = elem.get('style', '')

                if font_family:
                    fonts = [f.strip().strip("'\"") for f in font_family.split(',')]
                    info["fonts"].update(fonts)

                font_match = re.search(r'font-family\s*:\s*([^;]+)', style)
                if font_match:
                    fonts = [f.strip().strip("'\"") for f in font_match.group(1).split(',')]
                    info["fonts"].update(fonts)

        except Exception as e:
            print(f"ERROR analyzing {svg_path}: {e}")

        # Convert sets to sorted lists
        info["colors"] = sorted(info["colors"])
        info["fonts"] = sorted(info["fonts"])

        return info

    @staticmethod
    def generate_guide(
        artwork_dir: Path,
        output_file: Path,
        include_images: bool = True,
        recursive: bool = True
    ) -> bool:
        """Generate HTML style guide"""

        svg_files = list(artwork_dir.glob("**/*.svg" if recursive else "*.svg"))

        if not svg_files:
            print(f"No SVG files found in {artwork_dir}")
            return False

        print(f"Analyzing {len(svg_files)} SVG file(s)...")

        analyses = []
        all_colors = set()
        all_fonts = set()

        for svg_file in sorted(svg_files):
            analysis = StyleGuide.analyze_svg(svg_file)
            analyses.append(analysis)
            all_colors.update(analysis["colors"])
            all_fonts.update(analysis["fonts"])

        # Generate HTML
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Artwork Style Guide</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; padding: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        h1 {{ margin-bottom: 10px; color: #333; }}
        .timestamp {{ color: #999; font-size: 14px; margin-bottom: 30px; }}
        h2 {{ margin-top: 40px; margin-bottom: 20px; color: #444; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
        h3 {{ margin-top: 20px; margin-bottom: 15px; color: #555; }}

        .color-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 15px; margin: 20px 0; }}
        .color-swatch {{ display: flex; flex-direction: column; align-items: center; }}
        .color-box {{ width: 100%; aspect-ratio: 1; border-radius: 4px; border: 1px solid #ddd; margin-bottom: 8px; }}
        .color-code {{ font-family: monospace; font-size: 12px; background: #f0f0f0; padding: 4px 8px; border-radius: 3px; }}

        .file-section {{ margin-bottom: 40px; padding: 20px; background: #fafafa; border-radius: 4px; border-left: 4px solid #007bff; }}
        .file-name {{ font-weight: bold; color: #007bff; margin-bottom: 10px; }}
        .info-row {{ display: grid; grid-template-columns: 150px 1fr; margin: 8px 0; }}
        .info-label {{ font-weight: 600; color: #666; }}
        .info-value {{ color: #333; }}

        .fonts-list {{ list-style: none; margin: 10px 0; }}
        .fonts-list li {{ padding: 8px 0; border-bottom: 1px solid #eee; }}
        .fonts-list li:last-child {{ border-bottom: none; }}

        .elements {{ display: flex; flex-wrap: wrap; gap: 10px; }}
        .element-badge {{ background: #e7f3ff; color: #0066cc; padding: 4px 12px; border-radius: 20px; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Artwork Style Guide</h1>
        <p class="timestamp">Generated from {len(svg_files)} file(s)</p>

        <h2>Overall Color Palette</h2>
        <div class="color-grid">
"""

        for color in sorted(all_colors):
            html_content += f"""            <div class="color-swatch">
                <div class="color-box" style="background-color: {color};"></div>
                <span class="color-code">{color}</span>
            </div>
"""

        html_content += """        </div>
"""

        if all_fonts:
            html_content += f"""        <h2>Fonts Used</h2>
        <ul class="fonts-list">
"""
            for font in sorted(all_fonts):
                html_content += f"""            <li><strong>{font}</strong></li>
"""
            html_content += """        </ul>
"""

        html_content += """        <h2>Artwork Files</h2>
"""

        for analysis in analyses:
            html_content += f"""        <div class="file-section">
            <div class="file-name">{analysis['file']}</div>
"""
            if analysis['dimensions']:
                html_content += f"""            <div class="info-row">
                <div class="info-label">Dimensions:</div>
                <div class="info-value">{analysis['dimensions']}</div>
            </div>
"""

            if analysis['colors']:
                html_content += f"""            <div class="info-row">
                <div class="info-label">Colors:</div>
                <div class="info-value">
                    <div class="color-grid" style="grid-template-columns: repeat(auto-fit, minmax(80px, 1fr)); gap: 8px;">
"""
                for color in analysis['colors']:
                    html_content += f"""                        <div class="color-swatch">
                            <div class="color-box" style="background-color: {color};"></div>
                            <span class="color-code" style="font-size: 10px;">{color}</span>
                        </div>
"""
                html_content += """                    </div>
                </div>
            </div>
"""

            if analysis['fonts']:
                html_content += f"""            <div class="info-row">
                <div class="info-label">Fonts:</div>
                <div class="info-value">{', '.join(analysis['fonts'])}</div>
            </div>
"""

            if analysis['elements']:
                html_content += f"""            <div class="info-row">
                <div class="info-label">Elements:</div>
                <div class="info-value">
                    <div class="elements">
"""
                for elem, count in sorted(analysis['elements'].items()):
                    html_content += f"""                        <span class="element-badge">{elem} ×{count}</span>
"""
                html_content += """                    </div>
                </div>
            </div>
"""

            html_content += """        </div>
"""

        html_content += """    </div>
</body>
</html>
"""

        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"Style guide created: {output_file}")
            return True
        except Exception as e:
            print(f"ERROR creating style guide: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(
        description="Artwork utilities - Batch convert, extract colors, create montages, generate palettes, and optimize SVGs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
QUICK START EXAMPLES:

1. Extract colors from logos:
   python artwork.py colors --dir ./logos --hex

2. Convert SVG to PNG:
   python artwork.py convert --source svg --output png --dpi 96

3. Generate multiple color formats:
   python artwork.py palette --source svg --format json --output palette.json
   python artwork.py palette --source svg --format css --output colors.css

4. Create design documentation:
   python artwork.py styleguide --dir ./assets --output guide.html

5. Optimize and convert for web:
   python artwork.py optimize --dir ./src --output ./optimized
   python artwork.py convert --input-dir ./optimized --source svg --output png --dpi 96 --output-dir ./dist

6. Complete design system build:
   python artwork.py optimize --dir ./src --in-place
   python artwork.py palette --source svg --format json --output palette.json
   python artwork.py styleguide --dir ./src --output styleguide.html
   python artwork.py convert --source svg --output png --dpi 96 --output-dir ./dist
   python artwork.py montage --dir ./dist --output preview.png --tile 4x5

7. Multi-format campaign assets:
   python artwork.py convert --source svg --output png --dpi 96 --output-dir ./web
   python artwork.py convert --source svg --output png --dpi 192 --output-dir ./mobile
   python artwork.py convert --source svg --output tiff --dpi 300 --output-dir ./print
   python artwork.py montage --dir ./web --output preview-web.png
   python artwork.py montage --dir ./mobile --output preview-mobile.png

8. Git pre-commit optimization:
   python artwork.py optimize --dir ./src --in-place
   python artwork.py styleguide --dir ./src --output ./docs/guide.html
   git add .

For detailed documentation, see README.md or run:
  python artwork.py <command> --help
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to run')

    # Convert command
    convert_parser = subparsers.add_parser('convert', help='Batch convert vector files')
    convert_parser.add_argument('--input-dir', type=Path, default=Path.cwd(),
                               help='Directory containing files to convert')
    convert_parser.add_argument('--output-dir', type=Path, default=None,
                               help='Output directory (default: input_dir/out)')
    convert_parser.add_argument('--source', help='Source file format')
    convert_parser.add_argument('--output', help='Output file format')
    convert_parser.add_argument('--dpi', type=int, default=300, help='DPI for export')
    convert_parser.add_argument('--recursive', action='store_true', default=True,
                               help='Search recursively (default: True)')
    convert_parser.add_argument('--interactive', action='store_true',
                               help='Interactive mode (prompts for options)')

    # Colors command
    colors_parser = subparsers.add_parser('colors', help='Extract colors from SVG files')
    colors_parser.add_argument('--dir', type=Path, default=Path.cwd(),
                              help='Directory to search for SVG files')
    colors_parser.add_argument('--output', type=Path, default=None,
                              help='Save colors to file')
    colors_parser.add_argument('--hex', action='store_true',
                              help='Display colors in hex format')
    colors_parser.add_argument('--recursive', action='store_true', default=True,
                              help='Search recursively (default: True)')

    # Montage command
    montage_parser = subparsers.add_parser('montage', help='Create image contact sheet')
    montage_parser.add_argument('--dir', type=Path, default=Path.cwd(),
                               help='Directory containing images')
    montage_parser.add_argument('--output', type=Path, required=True,
                               help='Output montage file')
    montage_parser.add_argument('--pattern', default='*.png',
                               help='Image file pattern (default: *.png)')
    montage_parser.add_argument('--tile', default='3x4',
                               help='Tile layout (default: 3x4)')
    montage_parser.add_argument('--geometry', default='500x500+4+4>',
                               help='Image geometry (default: 500x500+4+4>)')
    montage_parser.add_argument('--label', action='store_true', default=True,
                               help='Add filename labels (default: True)')
    montage_parser.add_argument('--pointsize', type=int, default=16,
                               help='Label font size (default: 16)')
    montage_parser.add_argument('--background', default='#ffffff',
                               help='Background color (default: #ffffff)')
    montage_parser.add_argument('--foreground', default='#000000',
                               help='Text color (default: #000000)')
    montage_parser.add_argument('--auto-orient', action='store_true', default=True,
                               help='Auto-orient images (default: True)')
    montage_parser.add_argument('--recursive', action='store_true',
                               help='Search recursively')

    # Palette command
    palette_parser = subparsers.add_parser('palette', help='Generate color palettes')
    palette_parser.add_argument('--dir', type=Path, default=Path.cwd(),
                               help='Directory to analyze')
    palette_parser.add_argument('--output', type=Path,
                               help='Output palette file')
    palette_parser.add_argument('--format', choices=['json', 'css', 'palette'], default='json',
                               help='Output format (default: json)')
    palette_parser.add_argument('--source', choices=['images', 'svg'], default='images',
                               help='Source type (default: images)')
    palette_parser.add_argument('--num-colors', type=int, default=5,
                               help='Number of dominant colors (default: 5)')
    palette_parser.add_argument('--recursive', action='store_true', default=True,
                               help='Search recursively (default: True)')

    # Style guide command
    styleguide_parser = subparsers.add_parser('styleguide', help='Generate artwork style guide')
    styleguide_parser.add_argument('--dir', type=Path, default=Path.cwd(),
                                  help='Directory containing artwork')
    styleguide_parser.add_argument('--output', type=Path, required=True,
                                  help='Output HTML file')
    styleguide_parser.add_argument('--recursive', action='store_true', default=True,
                                  help='Search recursively (default: True)')

    # Optimize command
    optimize_parser = subparsers.add_parser('optimize', help='Optimize SVG files')
    optimize_parser.add_argument('--dir', type=Path, default=Path.cwd(),
                               help='Directory containing SVG files')
    optimize_parser.add_argument('--output', type=Path,
                               help='Output directory (default: creates .opt versions)')
    optimize_parser.add_argument('--in-place', action='store_true',
                               help='Optimize files in place')
    optimize_parser.add_argument('--recursive', action='store_true', default=True,
                               help='Search recursively (default: True)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Convert command
    if args.command == 'convert':
        config = ArtworkConfig()
        converter = InkscapeConverter(config)

        if not converter.inkscape_path:
            print("ERROR: Inkscape not found. Please install Inkscape.")
            return 1

        if args.interactive:
            print(f"\nInkscape: {converter.version}\n")
            print(f"Available input formats: {', '.join(config.valid_input_formats)}")
            source = input("Source format: ").strip().lower()
            if not source:
                return 1

            print(f"Available output formats: {', '.join(config.valid_output_formats)}")
            output = input("Output format: ").strip().lower()
            if not output:
                return 1

            dpi_input = input(f"DPI (default {config.dpi_default}): ").strip()
            dpi = int(dpi_input) if dpi_input else config.dpi_default
        else:
            source = args.source or input("Source format: ").strip().lower()
            output = args.output or input("Output format: ").strip().lower()
            dpi = args.dpi

        successful, total = converter.batch_convert(
            args.input_dir,
            source,
            output,
            args.output_dir,
            dpi,
            args.recursive
        )
        return 0 if successful == total else 1

    # Colors command
    elif args.command == 'colors':
        ColorExtractor.extract_batch(
            args.dir,
            args.recursive,
            args.output,
            args.hex
        )
        return 0

    # Montage command
    elif args.command == 'montage':
        success = Montage.create(
            args.dir,
            args.output,
            args.pattern,
            args.tile,
            args.geometry,
            args.label,
            args.pointsize,
            args.background,
            args.foreground,
            args.auto_orient,
            args.recursive
        )
        return 0 if success else 1

    # Palette command
    elif args.command == 'palette':
        if args.source == 'images':
            PaletteGenerator.generate_from_images(
                args.dir,
                args.num_colors,
                args.output,
                args.format,
                args.recursive
            )
        else:  # svg
            PaletteGenerator.generate_from_svg(
                args.dir,
                args.output,
                args.format,
                args.recursive
            )
        return 0

    # Style guide command
    elif args.command == 'styleguide':
        success = StyleGuide.generate_guide(
            args.dir,
            args.output,
            True,
            args.recursive
        )
        return 0 if success else 1

    # Optimize command
    elif args.command == 'optimize':
        successful, total = SVGOptimizer.batch_optimize(
            args.dir,
            args.output,
            args.recursive,
            args.in_place
        )
        return 0 if successful == total else 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
