#!/bin/bash

################################################################################
# IEEE Research Paper Compilation Script
# Automatically compiles LaTeX paper and cleans up auxiliary files
################################################################################

echo "=================================="
echo "IEEE PAPER COMPILATION SCRIPT"
echo "=================================="
echo ""

# Check if LaTeX is installed
if ! command -v pdflatex &> /dev/null; then
    echo "❌ ERROR: pdflatex not found!"
    echo ""
    echo "Please install LaTeX:"
    echo "  macOS:   brew install --cask mactex"
    echo "  Linux:   sudo apt-get install texlive-full"
    echo "  Windows: Download from https://miktex.org/"
    echo ""
    exit 1
fi

# Navigate to script directory
cd "$(dirname "$0")"

# Check if tex file exists
if [ ! -f "IEEE_Research_Paper.tex" ]; then
    echo "❌ ERROR: IEEE_Research_Paper.tex not found!"
    exit 1
fi

echo "📄 Found: IEEE_Research_Paper.tex"
echo ""
echo "🔨 Compiling LaTeX (pass 1/2)..."
pdflatex -interaction=nonstopmode IEEE_Research_Paper.tex > /dev/null 2>&1

if [ $? -ne 0 ]; then
    echo "❌ Compilation failed on pass 1!"
    echo "Run manually to see errors: pdflatex IEEE_Research_Paper.tex"
    exit 1
fi

echo "🔨 Compiling LaTeX (pass 2/2)..."
pdflatex -interaction=nonstopmode IEEE_Research_Paper.tex > /dev/null 2>&1

if [ $? -ne 0 ]; then
    echo "❌ Compilation failed on pass 2!"
    echo "Run manually to see errors: pdflatex IEEE_Research_Paper.tex"
    exit 1
fi

echo "✅ Compilation successful!"
echo ""

# Check if PDF was created
if [ -f "IEEE_Research_Paper.pdf" ]; then
    echo "📖 Created: IEEE_Research_Paper.pdf"
    PDF_SIZE=$(du -h IEEE_Research_Paper.pdf | cut -f1)
    echo "📊 File size: $PDF_SIZE"
else
    echo "⚠️  Warning: PDF file not found after compilation"
    exit 1
fi

echo ""
echo "🧹 Cleaning up auxiliary files..."

# Clean up LaTeX auxiliary files
rm -f *.aux *.log *.out *.toc *.bbl *.blg *.synctex.gz

echo "✅ Cleanup complete!"
echo ""
echo "=================================="
echo "✨ COMPILATION COMPLETE!"
echo "=================================="
echo ""
echo "Your PDF is ready: IEEE_Research_Paper.pdf"
echo ""
echo "To view the PDF:"
echo "  macOS:   open IEEE_Research_Paper.pdf"
echo "  Linux:   xdg-open IEEE_Research_Paper.pdf"
echo "  Windows: start IEEE_Research_Paper.pdf"
echo ""

# Offer to open the PDF automatically
read -p "Open PDF now? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open IEEE_Research_Paper.pdf
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open IEEE_Research_Paper.pdf
    else
        echo "Please open IEEE_Research_Paper.pdf manually"
    fi
    echo "✅ Opening PDF..."
fi

echo ""
echo "=================================="

