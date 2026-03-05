# Quick Reference Card

## Installation
```bash
chmod +x artwork.py
# Optional: pip install Pillow  (for better color extraction)
# Optional: npm install -g svgo  (for better SVG optimization)
```

## Commands at a Glance

### Convert - Batch Vector Conversion
```bash
python artwork.py convert --source svg --output png --dpi 300
python artwork.py convert --interactive                          # Prompt for options
python artwork.py convert --input-dir . --output-dir ./out --source svg --output png --dpi 96
```

### Colors - Extract Colors
```bash
python artwork.py colors --dir ./logos                           # Display RGB colors
python artwork.py colors --dir ./logos --hex                     # Display hex codes
python artwork.py colors --dir ./logos --output colors.txt
```

### Montage - Create Contact Sheet
```bash
python artwork.py montage --dir ./images --output montage.png
python artwork.py montage --dir ./images --output montage.png --tile 2x5 --geometry 800x800+5+5>
python artwork.py montage --dir ./images --output montage.png --background '#1a1a1a' --foreground '#ffffff'
```

### Palette - Generate Color Palettes
```bash
# From images (requires Pillow)
python artwork.py palette --dir ./images --output palette.json
python artwork.py palette --dir ./images --output palette.css --format css --num-colors 10

# From SVG files
python artwork.py palette --dir ./logos --source svg --output colors.json
python artwork.py palette --dir ./logos --source svg --output colors.css --format css
python artwork.py palette --dir ./logos --source svg --output colors.gpl --format palette
```

### Styleguide - Generate HTML Documentation
```bash
python artwork.py styleguide --dir ./logos --output styleguide.html
python artwork.py styleguide --dir ./assets --output guide.html --recursive
```

### Optimize - Compress SVG Files
```bash
python artwork.py optimize --dir ./logos                         # Creates .opt versions
python artwork.py optimize --dir ./logos --in-place               # Overwrites originals
python artwork.py optimize --dir ./logos --output ./optimized    # Save to directory
```

---

## Common Options

| Option | Description | Example |
|--------|-------------|---------|
| `--dir` | Directory to process | `--dir ./assets` |
| `--output` | Output file/directory | `--output result.png` |
| `--recursive` | Search subdirectories | `--recursive` (default: True) |
| `--format` | Output format | `--format json\|css\|palette` |
| `--dpi` | Dots per inch | `--dpi 300` |
| `--tile` | Grid layout | `--tile 3x4` |
| `--geometry` | Image size | `--geometry 500x500+4+4>` |
| `--source` | Input type | `--source images\|svg` |
| `--num-colors` | Number of colors | `--num-colors 7` |
| `--in-place` | Edit originals | `--in-place` |

---

## One-Liners

```bash
# Optimize and convert entire project
python artwork.py optimize --dir ./src --in-place && \
python artwork.py convert --source svg --output png --dpi 96

# Generate complete documentation
python artwork.py styleguide --dir . --output guide.html && \
python artwork.py palette --source svg --format css --output colors.css

# Create montage of exports
python artwork.py montage --dir ./dist --output preview.png --tile 4x5

# Export for multiple tools
python artwork.py palette --source svg --format json --output p.json && \
python artwork.py palette --source svg --format css --output p.css && \
python artwork.py palette --source svg --format palette --output p.gpl
```

---

## Supported Formats

### Vector Conversion (convert)
**Input**: svg, pdf, eps, emf, wmf, ps, ai, cdr
**Output**: svg, png, tiff, jpg, webp, pdf, eps, emf, wmf, ps, cdr

### Images (montage, palette from images)
**Supported**: PNG, JPG, JPEG, GIF, TIFF, BMP, WebP

### SVG (colors, styleguide, palette from svg, optimize)
**Format**: Scalable Vector Graphics (.svg)

---

## Palette Export Formats

| Format | Use Case | Content |
|--------|----------|---------|
| **json** | Web/development | Complete color data |
| **css** | Stylesheets | CSS custom properties |
| **palette** | GIMP/Photoshop | Simple RGB values |

---

## Configuration & Integration

### Make/Makefile
```makefile
.PHONY: art-optimize art-guide art-build

art-optimize:
	python artwork.py optimize --dir ./src --in-place

art-guide:
	python artwork.py styleguide --dir ./src --output ./docs/guide.html

art-build: art-optimize
	python artwork.py convert --source svg --output png --output-dir ./dist
	python artwork.py styleguide --dir ./src --output ./docs/guide.html
```

### NPM (package.json)
```json
{
  "scripts": {
    "art:optimize": "python artwork.py optimize --dir ./assets --in-place",
    "art:guide": "python artwork.py styleguide --dir ./assets --output ./docs/guide.html",
    "art:palette": "python artwork.py palette --source svg --format css --output ./src/styles/colors.css",
    "art:build": "npm run art:optimize && npm run art:palette && npm run art:guide"
  }
}
```

### GitHub Actions
```yaml
- name: Optimize and document artwork
  run: |
    python artwork.py optimize --dir ./src --in-place
    python artwork.py styleguide --dir ./src --output ./docs/guide.html
```

---

## Examples by Use Case

### Web Development
```bash
# 1. Optimize SVG files
python artwork.py optimize --dir ./src/assets --in-place

# 2. Export colors for CSS
python artwork.py palette --source svg --format css --output ./src/colors.css

# 3. Convert to PNG for fallback
python artwork.py convert --source svg --output png --dpi 96 --output-dir ./dist/images
```

### Design System
```bash
# Generate documentation
python artwork.py styleguide --dir ./design-system --output ./docs/guide.html

# Export colors for multiple tools
python artwork.py palette --source svg --format json --output palette.json
python artwork.py palette --source svg --format css --output palette.css
```

### Asset Optimization
```bash
# Reduce file sizes
python artwork.py optimize --dir ./assets --output ./dist/assets

# Create preview montage
python artwork.py montage --dir ./dist/assets --output preview.png --tile 4x5
```

### Documentation
```bash
# Extract brand colors
python artwork.py colors --dir ./brand --output brand-colors.txt --hex

# Generate style guide
python artwork.py styleguide --dir ./brand --output brand-guide.html

# Create color palette
python artwork.py palette --source svg --format css --output brand-colors.css
```

---

## Troubleshooting Quick Fixes

| Issue | Solution |
|-------|----------|
| Command not found | Make sure you're in the directory with `artwork.py` |
| Inkscape not found | Install from https://inkscape.org |
| ImageMagick not found | Install from https://imagemagick.org or via brew/apt |
| PIL not found | `pip install Pillow` |
| Want better optimization | `npm install -g svgo` or `pip install scour` |

---

## Performance Tips

- **Batch size**: Process up to 100 files in a few seconds
- **Optimization**: Use `--in-place` for faster processing
- **Recursion**: Disable `--recursive false` if processing huge trees
- **DPI**: Lower DPI (96) for web, higher (300) for print

---

## File Structure After Running

```
project/
├── src/
│   ├── logo.svg
│   ├── icon-*.svg
│   └── out/              ← convert output
├── dist/
│   └── logo.svg.opt      ← optimize output
├── docs/
│   ├── styleguide.html   ← styleguide output
│   └── guide.html
├── colors.css            ← palette output (css)
├── palette.json          ← palette output (json)
└── artwork.py
```

---

## Getting Help

```bash
python artwork.py --help                    # All commands
python artwork.py convert --help            # Specific command help
python artwork.py palette --help
python artwork.py styleguide --help
python artwork.py optimize --help
python artwork.py colors --help
python artwork.py montage --help
```

Read full docs in `README.md` for detailed information.
