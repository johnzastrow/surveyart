# Feature Examples & Tips

This document provides real-world examples for the three new features: **Palette Generation**, **Style Guides**, and **SVG Optimization**.

---

## Palette Generation

### What It Does
Extracts the dominant colors from images or all colors from SVG files, then exports them in formats useful for design and development.

### Examples

#### 1. Extract Dominant Colors from Product Images
```bash
python artwork.py palette --dir ./product-photos --output brand-palette.json --num-colors 7
```

This creates a JSON file like:
```json
{
  "images_analyzed": 5,
  "palettes": {
    "product_001.png": ["#e74c3c", "#2c3e50", "#ecf0f1"],
    "product_002.png": ["#3498db", "#95a5a6", "#f39c12"]
  },
  "overall_dominant": ["#2c3e50", "#e74c3c", "#3498db", "#ecf0f1", "#95a5a6", "#f39c12", "#f39c12"]
}
```

#### 2. Generate CSS Color Variables
```bash
python artwork.py palette --dir ./logo-images --output brand-colors.css --format css --source svg
```

Creates a CSS file you can directly import:
```css
:root {
  --color-1: #FF6B6B;
  --color-2: #4ECDC4;
  --color-3: #45B7D1;
  --color-4: #FFA07A;
  --color-5: #98D8C8;
}
```

Then use in your stylesheets:
```css
.button {
  background-color: var(--color-1);
  color: var(--color-5);
}
```

#### 3. Export for Design Tools (GIMP/Photoshop)
```bash
python artwork.py palette --dir ./artwork --format palette --output my-palette.gpl --source svg
```

Creates a palette file:
```
  255 107 107
  78  205 196
  69  183 209
  255 160 122
  152 216 200
```

Import into GIMP: Colors > Palettes > Import Palette

#### 4. Brand Color Documentation
```bash
python artwork.py palette --dir ./brand-assets --output palette.json --source svg --num-colors 15
```

Use the JSON output to:
- Generate brand guidelines
- Create color documentation
- Feed into design token systems
- Export to Figma/Adobe XD

### Tips & Tricks

**Extract colors after design changes:**
```bash
# Before making changes
python artwork.py palette --source svg --output old-colors.json

# After changes
python artwork.py palette --source svg --output new-colors.json

# Compare the JSON files to see what changed
```

**Multi-format export workflow:**
```bash
# Save in multiple formats for different tools
python artwork.py palette --format json --output palette.json &
python artwork.py palette --format css --output palette.css &
python artwork.py palette --format palette --output palette.gpl
```

**Track brand consistency:**
```bash
# Put palette.json in your repo
python artwork.py palette --source svg --output palette.json
git add palette.json
git commit -m "Update brand color palette"
```

---

## Style Guide Generation

### What It Does
Analyzes all your artwork (SVG files) and generates a beautiful HTML document showing colors, fonts, dimensions, and structure.

### Examples

#### 1. Create Design System Documentation
```bash
python artwork.py styleguide --dir ./design-system/icons --output design-guide.html
```

Opens in any browser to show:
- Overall color palette across all files
- All fonts used
- Individual file analysis
- Element types and counts

#### 2. Brand Asset Documentation
```bash
python artwork.py styleguide --dir ./brand-assets --output brand-styleguide.html --recursive
```

Great for:
- Documenting logo variations
- Showing color usage
- Listing fonts in use
- Sharing with stakeholders

#### 3. Icon System Documentation
```bash
python artwork.py styleguide --dir ./icon-library --output icon-guide.html
```

Shows at a glance:
- Dimensions of all icons
- Colors used across icon set
- Number of elements in each icon
- Font glyphs if using text-based icons

#### 4. Integration with CI/CD
```bash
# Generate style guide on every commit
python artwork.py styleguide --dir ./src/assets --output ./docs/styleguide.html
```

Add to your GitHub/GitLab pipeline to auto-update documentation.

### What's Included in the Generated HTML

1. **Color Section**
   - Color swatches
   - Hex codes
   - Used in which files

2. **Fonts Section**
   - List of all fonts used
   - Quick reference

3. **File-by-File Analysis**
   ```
   Logo.svg
   ├── Dimensions: 1024x1024
   ├── Colors: #FF6B6B, #2C3E50, #FFFFFF
   ├── Fonts: Helvetica, Arial
   └── Elements: path ×12, circle ×3, text ×2
   ```

### Customize Output

The generated HTML is self-contained (no external dependencies) and includes:
- Professional styling
- Color swatches
- Responsive design
- Print-friendly

### Tips & Tricks

**Auto-update documentation:**
```bash
# Add to your build script (npm, make, etc.)
npm run styleguide() {
  python artwork.py styleguide --dir ./assets --output ./public/styleguide.html
}
```

**Version tracking:**
```bash
# Keep dated versions of your style guide
python artwork.py styleguide --dir . --output styleguide-$(date +%Y%m%d).html
```

**Share with team:**
```bash
# Style guide is a single HTML file - easy to share
python artwork.py styleguide --dir . --output styleguide.html
# Email styleguide.html or upload to web server
```

**Monitor changes:**
```bash
# Generate before and after
python artwork.py styleguide --dir . --output old-guide.html
# Make changes...
python artwork.py styleguide --dir . --output new-guide.html
# Compare the files to see what changed
```

---

## SVG Optimization

### What It Does
Compresses SVG files by removing unnecessary metadata, comments, and optimizing the code structure.

### How It Works

The script tries three methods in order:
1. **svgo** (best compression) - `npm install -g svgo`
2. **scour** (good compression) - `pip install scour`
3. **Built-in** (basic compression) - always available

### Examples

#### 1. Optimize SVG Files Before Web Deployment
```bash
python artwork.py optimize --dir ./src/assets --output ./dist/assets
```

Shows something like:
```
Optimizing 12 SVG file(s)...
  logo.svg: 45823 → 12894 bytes (71.9% reduction)
  icon-home.svg: 2341 → 892 bytes (61.9% reduction)
  background.svg: 128945 → 24891 bytes (80.7% reduction)
...
Completed: 12/12 files optimized
```

#### 2. Optimize In Place
```bash
python artwork.py optimize --dir ./assets --in-place
```

Replaces originals with optimized versions. Great for version control.

#### 3. Optimize Before Git Commit
```bash
# Reduce file sizes before committing
python artwork.py optimize --dir ./src --in-place
git add .
git commit -m "Optimize SVG files"
```

#### 4. Create Optimized Build Artifacts
```bash
# Keep source, create optimized copies for distribution
python artwork.py optimize --dir ./src/icons --output ./build/icons
```

### Size Reduction Examples

Typical compression results depend on the SVG:

| File Type | Original | Optimized | Reduction |
|-----------|----------|-----------|-----------|
| Simple icon | 2.5 KB | 1.1 KB | 56% |
| Complex logo | 45 KB | 12 KB | 73% |
| Illustration | 120 KB | 28 KB | 77% |
| Exported from Illustrator | 89 KB | 15 KB | 83% |

### What Gets Optimized

**Removed:**
- XML comments
- Unnecessary attributes (id, class, unused styles)
- Extra whitespace
- Metadata and editor comments

**Preserved:**
- All visual content
- Colors and gradients
- Transforms
- Paths and shapes

### Installation Tips

**For best compression, install svgo:**
```bash
npm install -g svgo
```

**Or install scour:**
```bash
pip install scour
```

**Without external tools:**
The script still optimizes using built-in methods (removes ~40-50% in many cases)

### Tips & Tricks

**Check compression before/after:**
```bash
# Before
du -sh ./assets

# Optimize
python artwork.py optimize --dir ./assets --output ./assets-opt

# Check size reduction
du -sh ./assets-opt
```

**Optimize by file size (largest first):**
```bash
# See which files benefit most from optimization
ls -lhS *.svg | head -10
python artwork.py optimize --dir . --in-place
```

**Batch optimize entire project:**
```bash
#!/bin/bash
# Script to optimize all SVG files
for dir in src assets public dist; do
  if [ -d "$dir" ]; then
    python artwork.py optimize --dir "$dir" --in-place
  fi
done
```

**Pre-commit hook:**
Create `.git/hooks/pre-commit`:
```bash
#!/bin/bash
python artwork.py optimize --dir ./src/assets --in-place
git add ./src/assets
```

**CI/CD Integration:**
```yaml
# GitHub Actions example
- name: Optimize SVG files
  run: python artwork.py optimize --dir ./src --output ./dist

- name: Upload optimized assets
  uses: actions/upload-artifact@v2
  with:
    name: optimized-assets
    path: ./dist
```

---

## Combined Workflows

### Complete Design System Setup
```bash
#!/bin/bash

echo "🎨 Building design system documentation..."

# 1. Optimize source files
python artwork.py optimize --dir ./src/assets --in-place
echo "✓ Optimized SVG files"

# 2. Convert to web formats
python artwork.py convert --input-dir ./src/assets --source svg --output png \
  --dpi 96 --output-dir ./dist/assets
echo "✓ Converted to PNG"

# 3. Generate style guide
python artwork.py styleguide --dir ./src/assets --output ./docs/styleguide.html
echo "✓ Generated style guide"

# 4. Export color palette for web
python artwork.py palette --dir ./src/assets --source svg --format css \
  --output ./src/styles/colors.css
echo "✓ Generated CSS color variables"

# 5. Create preview montage
python artwork.py montage --dir ./dist/assets --output ./docs/preview.png --tile 4x5
echo "✓ Created preview montage"

echo "✨ Design system build complete!"
```

### Brand Asset Management
```bash
#!/bin/bash

TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Export for different uses
python artwork.py palette --source svg --format json \
  --output ./exports/palette_${TIMESTAMP}.json

python artwork.py styleguide --dir . \
  --output ./exports/styleguide_${TIMESTAMP}.html

python artwork.py optimize --dir ./src --output ./exports/optimized_${TIMESTAMP}

echo "Assets exported to ./exports/ with timestamp $TIMESTAMP"
```

### Quarterly Brand Audit
```bash
#!/bin/bash

# Track design system evolution
QUARTER=$(date +%Y_Q%q)
AUDIT_DIR="./audits/$QUARTER"
mkdir -p "$AUDIT_DIR"

python artwork.py styleguide --dir ./brand-assets --output "$AUDIT_DIR/styleguide.html"
python artwork.py palette --source svg --output "$AUDIT_DIR/palette.json"

echo "Quarterly audit saved to $AUDIT_DIR"
```

---

## Performance Notes

### Optimization Speed
- **Simple icons**: < 0.1s each
- **Complex logos**: 0.5-2s each
- **Batch of 100 files**: 10-30 seconds (depending on complexity)

### Palette Generation Speed
- **Images**: 0.5-2s per image (depends on size)
- **SVG files**: Very fast (< 0.1s per file)
- **100 SVG files**: < 5 seconds total

### Style Guide Generation Speed
- **10 files**: < 1 second
- **100 files**: 2-3 seconds
- **1000 files**: 30-60 seconds

---

## Troubleshooting

**Montage command not found?**
```bash
# Install ImageMagick
# macOS
brew install imagemagick

# Linux
sudo apt-get install imagemagick

# Windows (Git Bash / WSL)
# Download from https://imagemagick.org/script/download.php
```

**Inkscape not found?**
```bash
# Install from https://inkscape.org
# Make sure it's in your PATH
```

**PIL ImportError?**
```bash
pip install Pillow
```

**Want better SVG optimization?**
```bash
# Install svgo (best compression)
npm install -g svgo

# Or install scour
pip install scour
```

---

## Integration Examples

### Figma Plugin Workflow
```bash
# Export colors from Figma designs (saved as SVG)
python artwork.py palette --source svg --format json --output figma-colors.json

# Use in design system configuration
```

### Storybook Integration
```bash
# Generate style guide that mirrors your Storybook
python artwork.py styleguide --dir ./components/icons --output .storybook/icon-guide.html
```

### Next.js/React Project
```bash
# In package.json
"scripts": {
  "styles:update": "python artwork.py palette --source svg --format css --output src/styles/colors.css",
  "docs:styles": "python artwork.py styleguide --dir public/assets --output docs/styleguide.html",
  "optimize": "python artwork.py optimize --dir public/assets --in-place"
}
```

---

## Summary

- **Palette Generation**: Keep your color definitions consistent across tools
- **Style Guides**: Document your visual system automatically
- **SVG Optimization**: Reduce file sizes and load times
- **Combined**: Automate your entire design system workflow
