# Artwork Utilities

A unified Python tool for batch processing artwork files. Consolidates vector conversion, color extraction, montage creation, palette generation, style guide creation, and SVG optimization into a single script.

## Features

- **Batch Vector Conversion** - Convert SVG, PDF, EPS, and other formats using Inkscape
- **Color Extraction** - Extract hex colors from SVG files
- **Montage Creation** - Create image contact sheets with ImageMagick
- **Palette Generation** - Extract dominant colors from images or SVG files, export as JSON/CSS/palette
- **Style Guides** - Generate beautiful HTML style guides with colors, fonts, and dimensions
- **SVG Optimization** - Optimize SVG files using svgo, scour, or built-in compression

## Installation

### Requirements
- Python 3.7+
- Inkscape (for `convert` command)
- ImageMagick (for `montage` command)
- Optional: PIL/Pillow for enhanced palette generation (`pip install Pillow`)
- Optional: svgo or scour for better SVG optimization

### Setup
```bash
chmod +x artwork.py
```

## Commands

### 1. Convert - Batch Convert Vector Files

Convert vector graphics from one format to another.

```bash
# Interactive mode (prompts for options)
python artwork.py convert --interactive

# Batch convert SVG to PNG at 300 DPI
python artwork.py convert --source svg --output png --dpi 300

# Convert to different directory
python artwork.py convert --input-dir ./logos --output-dir ./exports \
  --source svg --output png --dpi 300

# Non-recursive (current directory only)
python artwork.py convert --source svg --output png --recursive false
```

**Supported formats**: svg, pdf, eps, emf, wmf, ps, ai, cdr (input); svg, png, tiff, jpg, webp, pdf, eps, emf, wmf, ps, cdr (output)

---

### 2. Colors - Extract Colors from SVG Files

Extract all hex color codes used in SVG files.

```bash
# Display colors in RGB format
python artwork.py colors --dir ./logos

# Display in hex format
python artwork.py colors --dir ./logos --hex

# Save to file
python artwork.py colors --dir ./logos --output colors.txt

# Non-recursive search
python artwork.py colors --dir ./logos --recursive false
```

**Output**: RGB format by default, hex format with `--hex` flag

---

### 3. Montage - Create Image Contact Sheets

Create a montage/contact sheet from multiple images.

```bash
# Create 3x4 montage from PNG files
python artwork.py montage --dir ./images --output contact.png

# Custom tile layout (2x5) and image size
python artwork.py montage --dir ./images --output contact.png \
  --tile 2x5 --geometry 800x800+5+5>

# No labels
python artwork.py montage --dir ./images --output contact.png --label false

# Dark background with light text
python artwork.py montage --dir ./images --output contact.png \
  --background '#1a1a1a' --foreground '#ffffff'

# All JPG files recursively
python artwork.py montage --dir ./images --output contact.png \
  --pattern '*.jpg' --recursive
```

**Options**:
- `--tile`: Layout grid (default: 3x4)
- `--geometry`: Image size and spacing (default: 500x500+4+4>)
- `--pointsize`: Label font size (default: 16)

---

### 4. Palette - Generate Color Palettes

Extract dominant colors from images or SVG files and generate palettes in multiple formats.

#### From Images:
```bash
# Extract 5 dominant colors from all images
python artwork.py palette --dir ./images --source images

# Save as JSON
python artwork.py palette --dir ./images --output palette.json --format json

# Save as CSS variables
python artwork.py palette --dir ./images --output palette.css --format css

# Save as GIMP/Photoshop palette format
python artwork.py palette --dir ./images --output palette.gpl --format palette

# Extract more colors
python artwork.py palette --dir ./images --num-colors 10 --output palette.json
```

**Requirements**: Install Pillow for image processing: `pip install Pillow`

#### From SVG Files:
```bash
# Extract all colors from SVG files
python artwork.py palette --dir ./logos --source svg

# Save to JSON
python artwork.py palette --dir ./logos --source svg --output colors.json

# Non-recursive
python artwork.py palette --dir ./logos --source svg --recursive false
```

**Output Formats**:
- **json**: Structured data with all color information
- **css**: CSS custom properties for direct use in stylesheets
- **palette**: Simple RGB values (one per line)

---

### 5. Styleguide - Generate Artwork Style Guides

Create a beautiful, interactive HTML style guide that documents your artwork.

```bash
# Generate style guide for all SVG files
python artwork.py styleguide --dir ./logos --output styleguide.html

# From subdirectories
python artwork.py styleguide --dir ./artwork --output guide.html --recursive

# Non-recursive
python artwork.py styleguide --dir . --output guide.html --recursive false
```

**Generated Guide Includes**:
- Overall color palette with swatches
- All fonts used across files
- Per-file analysis showing:
  - Dimensions/viewBox
  - Color swatches
  - Fonts
  - Element count (paths, circles, text, etc.)
- Professional HTML with responsive design

**Output**: Single self-contained HTML file that can be opened in any browser

---

### 6. Optimize - Optimize SVG Files

Reduce file sizes by removing unnecessary metadata and optimizing SVG structure.

```bash
# Optimize and create .opt versions
python artwork.py optimize --dir ./logos

# Optimize in place (overwrites originals)
python artwork.py optimize --dir ./logos --in-place

# Save optimized files to directory
python artwork.py optimize --dir ./logos --output ./optimized

# Non-recursive
python artwork.py optimize --dir ./logos --recursive false
```

**Optimization Tools** (auto-detected in order):
1. **svgo** - Best compression; install with: `npm install -g svgo`
2. **scour** - Good compression; install with: `pip install scour`
3. **Built-in** - Basic compression (removes comments, extra whitespace)

**Output**: Shows size reduction percentage for each file

---

## Comprehensive Examples (Simple to Complex)

### Example 1: Extract Colors from Your Artwork (Beginner)

**Goal**: See what colors you're using in your logo files

```bash
python artwork.py colors --dir ./logos --hex
```

**Output**:
```
#FF6B6B
#2C3E50
#FFFFFF
#4ECDC4
```

**Use case**: Quick color reference when designing

---

### Example 2: Create a Web-Ready PNG from SVG (Beginner)

**Goal**: Convert a single SVG logo to PNG for web use

```bash
python artwork.py convert --source svg --output png --dpi 96
```

**Output**: All SVG files in current directory converted to PNG at 96 DPI

**Use case**: Prepare artwork for web deployment

---

### Example 3: Generate Color Palette in Multiple Formats (Intermediate)

**Goal**: Export your brand colors for use in web, print, and design tools

```bash
#!/bin/bash

# Extract colors in three different formats
python artwork.py palette --source svg --format json --output brand-palette.json
python artwork.py palette --source svg --format css --output brand-colors.css
python artwork.py palette --source svg --format palette --output brand-colors.gpl

echo "✓ Generated:"
echo "  - brand-palette.json (for apps/APIs)"
echo "  - brand-colors.css (for stylesheets)"
echo "  - brand-colors.gpl (for Photoshop/GIMP)"
```

**Output files**:
- `brand-palette.json` - Structured data for development
- `brand-colors.css` - Ready-to-use CSS variables
- `brand-colors.gpl` - Import into design software

**Use case**: Share consistent colors across web, mobile, and design teams

---

### Example 4: Create Automated Design Documentation (Intermediate)

**Goal**: Generate a complete style guide from your artwork

```bash
python artwork.py styleguide --dir ./brand-assets --output styleguide.html
```

Then open `styleguide.html` in your browser to see:
- All colors used with swatches
- All fonts referenced
- Dimensions of each file
- Count of elements (paths, circles, text, etc.)

**Use case**: Share brand guidelines with stakeholders and teams

---

### Example 5: Optimize and Convert for Web (Intermediate)**

**Goal**: Optimize SVGs and export as web-ready PNGs in one workflow

```bash
#!/bin/bash

# Step 1: Optimize original SVG files to reduce size
python artwork.py optimize --dir ./src/assets --output ./optimized

# Step 2: Convert optimized SVGs to PNG for browsers that don't support SVG
python artwork.py convert --input-dir ./optimized --source svg --output png \
  --dpi 96 --output-dir ./dist/images

# Step 3: Create a preview montage of all exports
python artwork.py montage --dir ./dist/images --output preview.png --tile 3x4

echo "✓ Web assets ready in ./dist/images"
echo "✓ Preview: preview.png"
```

**Result**: Production-ready assets with reduced file sizes

**Use case**: Prepare assets for production deployment

---

### Example 6: Complete Design System Build (Advanced)

**Goal**: Build an entire design system documentation and assets from scratch

```bash
#!/bin/bash

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BUILD_DIR="./build_$TIMESTAMP"

mkdir -p "$BUILD_DIR/assets" "$BUILD_DIR/docs"

echo "🎨 Building design system..."

# 1. Optimize all source SVG files
echo "1️⃣  Optimizing SVG files..."
python artwork.py optimize --dir ./src/assets --in-place

# 2. Extract and export color palette for web development
echo "2️⃣  Exporting color palettes..."
python artwork.py palette --source svg --format json \
  --output "$BUILD_DIR/palette.json"
python artwork.py palette --source svg --format css \
  --output "$BUILD_DIR/colors.css"

# 3. Generate HTML style guide
echo "3️⃣  Generating style guide..."
python artwork.py styleguide --dir ./src/assets \
  --output "$BUILD_DIR/docs/styleguide.html"

# 4. Convert all SVGs to PNG for raster support
echo "4️⃣  Converting to PNG (96 DPI for web)..."
python artwork.py convert --input-dir ./src/assets --source svg --output png \
  --dpi 96 --output-dir "$BUILD_DIR/assets/png"

# 5. Create high-DPI versions for print
echo "5️⃣  Converting to PNG (300 DPI for print)..."
python artwork.py convert --input-dir ./src/assets --source svg --output png \
  --dpi 300 --output-dir "$BUILD_DIR/assets/png-print"

# 6. Extract color usage information
echo "6️⃣  Documenting colors used..."
python artwork.py colors --dir ./src/assets --hex \
  --output "$BUILD_DIR/docs/all-colors.txt"

# 7. Create preview montages
echo "7️⃣  Creating preview montages..."
python artwork.py montage --dir "$BUILD_DIR/assets/png" --output "$BUILD_DIR/docs/web-preview.png" --tile 4x5
python artwork.py montage --dir "$BUILD_DIR/assets/png-print" --output "$BUILD_DIR/docs/print-preview.png" --tile 3x4

echo ""
echo "✅ Design system build complete!"
echo "📁 Output: $BUILD_DIR/"
echo "📄 Documentation: $BUILD_DIR/docs/styleguide.html"
echo "🎨 Palette: $BUILD_DIR/palette.json and colors.css"
echo "📦 Assets: $BUILD_DIR/assets/"
```

**Result**:
- Complete design system with all assets
- HTML documentation with style guide
- Color palettes in multiple formats
- Web and print versions
- Preview montages

**Use case**: Enterprise design system documentation and distribution

---

### Example 7: Continuous Integration / Git Workflow (Advanced)

**Goal**: Automatically optimize and document artwork on every commit

```bash
#!/bin/bash
# Save this as .git/hooks/pre-commit (make it executable)

echo "🎨 Artwork pre-commit checks..."

# Optimize all SVG files before commit
python artwork.py optimize --dir ./src/assets --in-place

# Check if any files were modified
if git diff --quiet src/assets/; then
    echo "✓ SVG files already optimized"
else
    echo "⚡ SVG files optimized, adding to commit..."
    git add src/assets/
fi

# Generate updated style guide
python artwork.py styleguide --dir ./src/assets --output ./docs/styleguide.html
if [ -f "./docs/styleguide.html" ]; then
    git add ./docs/styleguide.html
    echo "📋 Style guide updated"
fi

# Export color palette for CI/CD
python artwork.py palette --source svg --format json --output ./config/colors.json
git add ./config/colors.json
echo "🎨 Color palette exported"

echo "✅ Artwork checks complete"
```

**Workflow**:
1. Developer commits artwork changes
2. Pre-commit hook automatically:
   - Optimizes all SVG files
   - Regenerates style guide
   - Exports color palette
3. Updated files are added to commit

**Use case**: Keep artwork optimized and documentation in sync automatically

---

### Example 8: Complete Marketing Campaign Build Pipeline (Expert)

**Goal**: Multi-format export for web, mobile, print, and social media

```bash
#!/bin/bash

# Complex production pipeline with multiple output formats

CAMPAIGN="summer-2024"
SOURCE_DIR="./campaigns/$CAMPAIGN"
OUTPUT_DIR="./dist/$CAMPAIGN"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "$OUTPUT_DIR"/{web,mobile,print,social,docs}

echo "🚀 Building $CAMPAIGN campaign assets..."

# Phase 1: Optimize source files
echo "Phase 1: Optimizing source files..."
python artwork.py optimize --dir "$SOURCE_DIR" --output "$OUTPUT_DIR/.optimized"

# Phase 2: Generate design documentation
echo "Phase 2: Generating documentation..."
python artwork.py styleguide --dir "$SOURCE_DIR" \
  --output "$OUTPUT_DIR/docs/design-guide.html"

python artwork.py palette --source svg --format json \
  --output "$OUTPUT_DIR/docs/color-palette.json"

python artwork.py palette --source svg --format css \
  --output "$OUTPUT_DIR/docs/colors.css"

python artwork.py colors --dir "$SOURCE_DIR" --hex \
  --output "$OUTPUT_DIR/docs/color-list.txt"

# Phase 3: Web assets (96 DPI, multiple formats)
echo "Phase 3: Creating web assets..."
python artwork.py convert --input-dir "$OUTPUT_DIR/.optimized" --source svg \
  --output png --dpi 96 --output-dir "$OUTPUT_DIR/web/png"
python artwork.py convert --input-dir "$OUTPUT_DIR/.optimized" --source svg \
  --output webp --dpi 96 --output-dir "$OUTPUT_DIR/web/webp"

# Phase 4: Mobile assets (1.5x and 2x scales for retina)
echo "Phase 4: Creating mobile assets..."
# Note: Would need additional scaling logic for true 1.5x/2x versions
python artwork.py convert --input-dir "$OUTPUT_DIR/.optimized" --source svg \
  --output png --dpi 144 --output-dir "$OUTPUT_DIR/mobile/x1.5"
python artwork.py convert --input-dir "$OUTPUT_DIR/.optimized" --source svg \
  --output png --dpi 192 --output-dir "$OUTPUT_DIR/mobile/x2"

# Phase 5: Print assets (300 DPI)
echo "Phase 5: Creating print assets..."
python artwork.py convert --input-dir "$OUTPUT_DIR/.optimized" --source svg \
  --output tiff --dpi 300 --output-dir "$OUTPUT_DIR/print"

# Phase 6: Social media assets
echo "Phase 6: Creating social media assets..."
python artwork.py convert --input-dir "$OUTPUT_DIR/.optimized" --source svg \
  --output jpg --dpi 96 --output-dir "$OUTPUT_DIR/social"

# Phase 7: Create preview montages
echo "Phase 7: Creating preview montages..."
python artwork.py montage --dir "$OUTPUT_DIR/web/png" \
  --output "$OUTPUT_DIR/docs/web-preview.png" --tile 4x5 --geometry 400x400+3+3>

python artwork.py montage --dir "$OUTPUT_DIR/social" \
  --output "$OUTPUT_DIR/docs/social-preview.png" --tile 2x3 --geometry 600x600+4+4>

# Phase 8: Generate asset inventory
echo "Phase 8: Generating asset inventory..."
cat > "$OUTPUT_DIR/MANIFEST.txt" << EOF
Campaign: $CAMPAIGN
Generated: $TIMESTAMP

Directory Structure:
├── docs/
│   ├── design-guide.html      - Full design documentation
│   ├── color-palette.json     - Color data for integration
│   ├── colors.css             - CSS variables
│   ├── color-list.txt         - Simple color reference
│   ├── web-preview.png        - Web asset preview
│   └── social-preview.png     - Social preview
├── web/
│   ├── png/                   - PNG assets (96 DPI)
│   └── webp/                  - WebP assets (96 DPI)
├── mobile/
│   ├── x1.5/                  - 1.5x scale (144 DPI)
│   └── x2/                    - 2x scale for retina (192 DPI)
├── print/
│   └── *.tiff                 - Print-ready (300 DPI)
└── social/
    └── *.jpg                  - Social media (96 DPI)

File counts:
$(find "$OUTPUT_DIR" -type f | wc -l) total files
$(find "$OUTPUT_DIR/web" -type f | wc -l) web assets
$(find "$OUTPUT_DIR/mobile" -type f | wc -l) mobile assets
$(find "$OUTPUT_DIR/print" -type f | wc -l) print assets
$(find "$OUTPUT_DIR/social" -type f | wc -l) social assets

Total size: $(du -sh "$OUTPUT_DIR" | cut -f1)

Colors used: $(grep -c "^#" "$OUTPUT_DIR/docs/color-list.txt") unique colors

EOF

echo ""
echo "✅ Campaign build complete!"
echo "📁 Assets: $OUTPUT_DIR/"
echo "📊 Manifest: $OUTPUT_DIR/MANIFEST.txt"
echo "📋 Design guide: $OUTPUT_DIR/docs/design-guide.html"
echo ""
echo "Ready for deployment to:"
echo "  📱 Web (web/)"
echo "  📱 Mobile (mobile/)"
echo "  🖨️  Print (print/)"
echo "  📱 Social (social/)"
```

**What this does**:
1. Optimizes all source files
2. Generates complete design documentation (HTML + JSON + CSS)
3. Creates web-optimized assets (PNG, WebP at 96 DPI)
4. Creates mobile assets at multiple scales (1.5x, 2x for retina)
5. Creates print-ready assets (TIFF at 300 DPI)
6. Creates social media assets (JPG)
7. Generates preview montages
8. Creates manifest file with inventory and metadata

**Output structure**:
```
dist/summer-2024/
├── docs/                  - All documentation
├── web/                   - Web-optimized (multiple formats)
├── mobile/                - Mobile (scaled)
├── print/                 - Print-ready
├── social/                - Social media
└── MANIFEST.txt           - Asset inventory
```

**Use case**: Large-scale marketing campaigns with multiple platforms and deliverables

---

## Examples - Common Workflows

### Complete Artwork Processing Pipeline

```bash
# 1. Convert all artwork to web-ready PNG
python artwork.py convert --source svg --output png --dpi 150 --output-dir ./web

# 2. Optimize original SVG files
python artwork.py optimize --dir . --in-place

# 3. Generate style guide
python artwork.py styleguide --dir . --output styleguide.html

# 4. Extract and save color palette for web development
python artwork.py palette --dir . --source svg --format css --output colors.css

# 5. Create montage of all final exports
python artwork.py montage --dir ./web --output montage.png --tile 3x4
```

### Design System Documentation

```bash
# Generate comprehensive style guide
python artwork.py styleguide --dir ./design-system --output design-guide.html

# Export color palettes in multiple formats for different tools
python artwork.py palette --dir . --source svg --output palette.json --format json
python artwork.py palette --dir . --source svg --output palette.css --format css
python artwork.py palette --dir . --source svg --output palette.gpl --format palette
```

### Web Optimization

```bash
# Optimize all SVG files
python artwork.py optimize --dir ./src --in-place

# Convert to PNG for raster fallback
python artwork.py convert --source svg --output png --dpi 96

# Create sprite-like montage
python artwork.py montage --dir ./dist --output sprites.png --tile 4x8 --geometry 256x256+2+2>
```

---

## Integration Tips

### With Build Systems

**Make**:
```makefile
.PHONY: optimize styleguide convert-web

optimize:
	python artwork.py optimize --dir ./src/assets --in-place

styleguide:
	python artwork.py styleguide --dir ./src/assets --output ./docs/styleguide.html

convert-web:
	python artwork.py convert --input-dir ./src/assets --source svg --output png --dpi 96 --output-dir ./public/images
```

**NPM scripts** (in package.json):
```json
{
  "scripts": {
    "artwork:optimize": "python artwork.py optimize --dir ./assets --in-place",
    "artwork:guide": "python artwork.py styleguide --dir ./assets --output ./docs/guide.html",
    "artwork:build": "python artwork.py convert --input-dir ./src/svg --source svg --output png --output-dir ./public/img"
  }
}
```

### VS Code Configuration

Create `.vscode/tasks.json`:
```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Generate Style Guide",
      "type": "shell",
      "command": "python",
      "args": ["artwork.py", "styleguide", "--dir", ".", "--output", "styleguide.html"],
      "problemMatcher": []
    }
  ]
}
```

---

## Troubleshooting

### Inkscape not found
- Windows: Install from https://inkscape.org
- Linux: `sudo apt-get install inkscape`
- macOS: `brew install inkscape`

### ImageMagick not found
- Windows: Download from https://imagemagick.org/
- Linux: `sudo apt-get install imagemagick`
- macOS: `brew install imagemagick`

### PIL/Pillow not available (for palette generation)
```bash
pip install Pillow
```

### SVG Optimization could be better
Install svgo for best results:
```bash
npm install -g svgo
```

Or install scour:
```bash
pip install scour
```

---

## Performance Notes

- **Batch operations** are optimized for processing many files
- **Color extraction** is fast; uses regex for hex codes
- **Style guides** scale well to hundreds of files
- **SVG optimization** is slowest; consider limiting recursion for very large trees

---

## License

Created from original batch scripts. Use freely for personal and commercial projects.
