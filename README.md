# Climate Market Efficiency Analysis

This repository contains the research code and analysis for the paper "Climate Events and Market Efficiency: An Event Study Analysis". 

## Project Structure

```
├── data/                    # Raw and processed datasets
│   ├── raw/                # Original data files
│   └── processed/          # Cleaned and processed data
├── scripts/                # Analysis scripts
│   └── analysis/           # Event study analysis code
├── paper/                  # Manuscript files
│   └── manuscript/         # Main paper document
├── reports/                # Generated reports and figures
│   └── figures/            # All figures used in paper
└── outputs/                # Final outputs and results
    └── paper/              # Final paper in various formats
```

## Reproducibility

To reproduce the analysis:

1. Ensure all data files are in the `data/` directory
2. Run the main event study analysis: `python scripts/analysis/event_study.py`
3. The results will be generated in `reports/` and `outputs/paper/`

## Data Sources

- NOAA Storm Events Database (2000-2025)
- Yahoo Finance market data
- EMDAT disaster database for EU/Asia events

## Software Requirements

- Python 3.8+
- Pandas, NumPy, SciPy, Scikit-learn
- Matplotlib, Seaborn for visualization
- Pandoc for document conversion
- LaTeX (optional, for PDF generation)

## Paper Output

The final paper is available in multiple formats:
- Markdown: `paper/manuscript/climate_market_efficiency_paper.md`
- HTML with embedded figures: `outputs/paper/climate_market_efficiency_paper_final.html`