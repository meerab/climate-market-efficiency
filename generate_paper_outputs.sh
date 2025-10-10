#!/bin/bash
# Professional PDF Generation for Climate Market Efficiency Paper
# This script creates multiple output formats suitable for academic publication

set -e  # Exit on any error

echo "🚀 Starting Professional Paper Generation Process"
echo "=================================================="

# Store the original directory
ORIGINAL_DIR=$(pwd)

# Create output directory if it doesn't exist
mkdir -p outputs/paper

# Method 1: Try to generate PDF with pandoc + LaTeX (if available)
echo "📝 Attempting PDF generation with pandoc..."

# Create a temporary working directory with proper structure
WORK_DIR=$(mktemp -d -t paper_generation_XXXXX)
echo "📁 Working in temporary directory: $WORK_DIR"

# Copy the manuscript
cp paper/manuscript/climate_market_efficiency_paper.md "$WORK_DIR/paper.md"

# Create proper directory structure for figures and copy them
mkdir -p "$WORK_DIR/reports/figures/"
cp -r reports/figures/* "$WORK_DIR/reports/figures/" 2>/dev/null || echo "⚠️ No figures found in reports/figures/"

# Also mirror a local figures directory next to paper.md for engines that don't like parent-relative paths
mkdir -p "$WORK_DIR/figures"
cp -r reports/figures/* "$WORK_DIR/figures/" 2>/dev/null || true

# Check if LaTeX is available
if command -v pdflatex >/dev/null 2>&1 || command -v xelatex >/dev/null 2>&1; then
    echo "✅ LaTeX detected. Creating professional PDF..."
    
    # Determine which LaTeX engine is available
    if command -v xelatex >/dev/null 2>&1; then
        LATEX_ENGINE="xelatex"
    else
        LATEX_ENGINE="pdflatex"
    fi
    
    cd "$WORK_DIR"
    
    # Create PDF with embedded figures
    if pandoc paper.md \
        --output="climate_market_efficiency_analysis.pdf" \
        --pdf-engine="$LATEX_ENGINE" \
        --variable=mainfont:"Times New Roman" \
        --variable=geometry:margin=1in \
        --variable=papersize:a4 \
        --variable=colorlinks=true \
        --variable=linkcolor=blue \
        --variable=urlcolor=blue \
        --variable=citecolor=blue \
        --resource-path=".:$WORK_DIR:$WORK_DIR/reports:$WORK_DIR/reports/figures:$ORIGINAL_DIR:$ORIGINAL_DIR/reports:$ORIGINAL_DIR/reports/figures" \
        --table-of-contents \
        --toc-depth=2 \
        --number-sections \
        --standalone \
        --dpi=300; then
        
        echo "✅ Professional PDF created successfully"
        cp climate_market_efficiency_analysis.pdf "$ORIGINAL_DIR/outputs/paper/"
    else
        echo "❌ LaTeX PDF generation failed, proceeding with alternative methods..."
    fi
    
    cd - > /dev/null
else
    echo "⚠️ LaTeX not detected. Creating HTML output as primary format."
    echo "   To generate PDF, install a LaTeX distribution (TeXLive, MiKTeX, or MacTeX)"
fi

# Method 2: Create HTML with embedded resources (primary fallback)
echo "🌐 Creating HTML output with embedded figures..."
cd "$WORK_DIR"

if pandoc paper.md \
    --output="climate_market_efficiency_analysis.html" \
    --standalone \
    --embed-resources \
    --self-contained \
    --resource-path=".:$WORK_DIR:$WORK_DIR/reports:$WORK_DIR/reports/figures:$ORIGINAL_DIR:$ORIGINAL_DIR/reports:$ORIGINAL_DIR/reports/figures" \
    --css <(echo "
body { 
    font-family: Georgia, serif; 
    line-height: 1.6; 
    margin: 40px auto; 
    max-width: 750px; 
    padding: 0 10px; 
    color: #333;
}
h1, h2, h3 { color: #2a4d69; }
table { 
    border-collapse: collapse; 
    width: 100%; 
    margin: 20px 0; 
}
th, td { 
    border: 1px solid #ddd; 
    padding: 12px; 
    text-align: left; 
}
th { 
    background-color: #f2f2f2; 
    font-weight: bold; 
}
code { 
    background-color: #f4f4f4; 
    padding: 2px 4px; 
    border-radius: 3px; 
}
pre { 
    background-color: #f4f4f4; 
    padding: 12px; 
    border-radius: 5px; 
    overflow-x: auto; 
}
") \
    --metadata title="Climate Events and Market Efficiency: An Event Study Analysis"; then
    
    echo "✅ Professional HTML with embedded figures created"
    cp climate_market_efficiency_analysis.html "$ORIGINAL_DIR/outputs/paper/"
else
    echo "❌ HTML generation failed"
fi

cd - > /dev/null

# Method 3: Create an alternative PDF using wkhtmltopdf if available (for CI/CD compatibility)
if command -v wkhtmltopdf >/dev/null 2>&1; then
    echo "📄 Creating PDF from HTML using wkhtmltopdf..."
    if [ -f "outputs/paper/climate_market_efficiency_analysis.html" ]; then
        wkhtmltopdf --margin-top 20 --margin-right 15 --margin-bottom 20 --margin-left 15 \
            --enable-local-file-access \
            "$ORIGINAL_DIR/outputs/paper/climate_market_efficiency_analysis.html" \
            "$ORIGINAL_DIR/outputs/paper/climate_market_efficiency_analysis_wkhtml.pdf"
        echo "✅ PDF created with wkhtmltopdf"
    fi
fi

# Clean up temporary directory
rm -rf "$WORK_DIR"

# Create a publication-ready summary
cat > outputs/paper/GENERATION_SUMMARY.md << 'EOF'
# Publication Output Summary

## Generated Files

1. **HTML Format** (Primary): `climate_market_efficiency_analysis.html`
   - ✅ All figures embedded
   - ✅ Self-contained and portable
   - ✅ Suitable for web viewing and academic submission
   
2. **PDF Format** (LaTeX-based): `climate_market_efficiency_analysis.pdf`
   - ✅ Professional typesetting
   - ✅ All figures embedded
   - ⚠️ Only created if LaTeX is available

3. **PDF Format** (Alternative): `climate_market_efficiency_analysis_wkhtml.pdf`  
   - ✅ Created with wkhtmltopdf if available
   - ⚠️ Alternative to LaTeX-based PDF

## For Academic Submission

### SSRN/ArXiv Submission:
- Submit the HTML file (with embedded figures) or PDF if LaTeX was available
- Include the figures directory separately if required by venue

### Journal Submission:
- Use the LaTeX-generated PDF if available for highest quality
- Otherwise, the HTML file renders well in most academic systems

## Requirements for Full PDF Generation
- LaTeX distribution (TeXLive, MiKTeX, or MacTeX)
- Pandoc
- Required LaTeX packages: geometry, hyperref, xcolor, graphicx, longtable

The repository is now publication-ready with multiple output formats.
EOF

echo "✅ Paper generation process completed!"
echo "📁 Generated outputs are in outputs/paper/"
echo "📄 View GENERATION_SUMMARY.md for details on each output format"