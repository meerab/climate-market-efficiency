#!/bin/bash
# Script to convert the manuscript to PDF with properly embedded figures

# Create a temporary directory for the conversion
mkdir -p temp_paper_conversion
cd temp_paper_conversion

# Copy the manuscript to the temp directory
cp ../paper/manuscript/climate_market_efficiency_paper.md ./

# Create the figures directory structure and copy figures
mkdir -p reports/figures/
cp -r ../reports/figures/* reports/figures/

# Convert to PDF using pandoc with HTML fallback if LaTeX is not available
if command -v xelatex >/dev/null 2>&1 || command -v pdflatex >/dev/null 2>&1; then
    # LaTeX is available, use it
    echo "LaTeX found, converting to PDF with embedded figures..."
    pandoc climate_market_efficiency_paper.md -o climate_market_efficiency_paper_with_figures.pdf --variable papersize=a4 --variable geometry=margin=1in --standalone
else
    # LaTeX is not available, convert to HTML with embedded figures
    echo "LaTeX not found, converting to HTML with embedded figures..."
    pandoc climate_market_efficiency_paper.md -o climate_market_efficiency_paper_with_figures.html --standalone --self-contained
    echo "Note: LaTeX is required to generate a PDF. The HTML output includes all figures."
fi

# Move the output back to the outputs/paper directory
mkdir -p ../outputs/paper/
if [ -f climate_market_efficiency_paper_with_figures.pdf ]; then
    mv climate_market_efficiency_paper_with_figures.pdf ../outputs/paper/
    echo "PDF with embedded figures created successfully."
elif [ -f climate_market_efficiency_paper_with_figures.html ]; then
    mv climate_market_efficiency_paper_with_figures.html ../outputs/paper/
    echo "HTML with embedded figures created successfully (LaTeX required for PDF)."
fi

# Clean up
cd ..
rm -rf temp_paper_conversion