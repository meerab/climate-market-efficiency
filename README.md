# Climate Events and Market Efficiency: An Event Study Analysis

[![DOI](https://zenodo.org/badge/1073602960.svg)](https://doi.org/10.5281/zenodo.17314885)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Build](https://img.shields.io/badge/build-ready-brightgreen.svg)]()
[![Release](https://img.shields.io/badge/version-1.0.0-blue.svg)]()

**A comprehensive event study analysis examining market reactions to climate events and testing market efficiency in climate contexts.**

---

## Executive Summary

This repository contains a comprehensive event study analysis examining market reactions to climate events across US, EU, and Asian markets from 2000–2025. Using standard event study methodology with market model estimation, we analyze large-scale storm event datasets to test market efficiency in climate contexts across three major global regions.

### Key Findings
- Mixed evidence: XLE shows small but statistically significant negative event-day AR (~-0.06%, p < 0.001); SPY and QQQ are not significant.
- Regional heterogeneity: EU proxies (EZU, VGK) show small, statistically significant positive event-day AR.
- Asian markets: Show heterogeneous responses with significant variations across countries and sectors.
- Global scope: First comprehensive comparison of climate market responses across US, EU, and Asia.
- Robustness: Findings persist under alternative windows and with multiple-testing adjustments (Bonferroni/FDR).

---

## Quick Start

### Installation & Setup

```bash
# Clone the repository
# Replace with actual repository URL when available
git clone https://github.com/meerab/climate-market-efficiency.git
cd climate-market-efficiency

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Extract NOAA data for full analysis
python extract_noaa_data.py

# Clean and validate data
python clean_data.py
python clean_eu_data.py  # Clean EU data quality issues
python validate_data.py

# Run complete analysis
python event_study_analysis.py
```

### Docker Setup

```bash
# Build Docker image
docker build -t climate-analysis .

# Run analysis
docker run -p 8888:8888 climate-analysis

# Access Jupyter notebooks
open http://localhost:8888
```

---

## Research Overview

### Sample Period (2000–2025)
- US Raw Universe: ~1,554,063 storm-event records
- EU Raw Universe: ~1,372 records (cleaned to 438 high-quality events, 2005-2025)
- Asia Raw Universe: ~4,118 records (significant disasters across major Asian countries)
- Analyzed Sample: 250 non-overlapping, high-severity events with adequate market data
- Markets (US): XLE, SPY, QQQ
- Markets (EU): EZU, VGK
- Markets (Asia): 11 symbols across 8 countries

Important: Event count differences reflect reporting standards (NOAA comprehensive vs. EMDAT significant disasters), not actual climate differences.

---

## Analysis Results (2000–2025)

Global regional comparison figures:
- USA vs EU: `reports/figures/usa_eu_comparison.png`
- EU vs Asia: `reports/figures/eu_asia_comparison.png`
- USA vs Asia: `reports/figures/usa_asia_comparison.png`
- Combined Regional Analysis: `reports/figures/combined_regional_analysis.png`
- Regional Summary Dashboard: `reports/figures/regional_summary_dashboard.png`

---

## Project Structure

```
climate-market-efficiency/
├── data/
│   ├── raw/
│   ├── processed/
│   └── outputs/
├── noaa_data/
├── notebooks/
├── paper/
│   ├── manuscript/
│   ├── journal_submission/
│   └── figures/
├── reports/
│   └── figures/
├── docs/
├── src/
├── scripts/
├── tests/
├── requirements.txt
├── Dockerfile
├── CITATION.bib
├── LICENSE
└── README.md
```

---

## Usage

```bash
# Clean and validate data first
python clean_data.py
python validate_data.py

# Run main event study analysis
python event_study_analysis.py

# Enhanced analysis with subsamples
python enhanced_analysis.py
```

Testing and coverage:
```bash
python -m pytest tests/
python -m pytest tests/ --cov=. --cov-report=html
```

---

## Research Paper

- Manuscript: `paper/manuscript/climate_market_efficiency_paper.md`
- Embedded-figure HTML: `outputs/paper/climate_market_efficiency_analysis.html`
- PDF with embedded figures: generated when LaTeX is installed via `generate_paper_outputs.sh`

---

## Data Sources

- NOAA Storm Events Database (2000–2025)
- EMDAT (EU/Asia) cleaned to high-quality subsets
- Yahoo Finance market data (XLE, SPY, QQQ; plus EU/Asia proxies)

---

## Data availability

The full combined dataset bundle is provided as a single archive for convenience:

- Bundle: `all_data_combined.tar.gz`
- Contains: `data/raw/`, `data/processed/`, `noaa_data/`, `asia.csv`, `public_emdat_custom_request_2025-10-07.csv`
- SHA-256: `20ace0ce912e833ff66f51125122569c92ff43b62f34d653511fd8cf41392cd0`
- Size: 277,589,112 bytes (~265 MB)

Download (from GitHub Releases) and unpack to the project root:

```bash
sh scripts/data_processing/unpack_all_data.sh \
  --archive all_data_combined.tar.gz \
  --sha256 20ace0ce912e833ff66f51125122569c92ff43b62f34d653511fd8cf41392cd0
```

Manual unpack (without script):

```bash
shasum -a 256 all_data_combined.tar.gz  # verify matches the SHA-256 above
tar -xzf all_data_combined.tar.gz -C .
```

Note: The archive is not stored in git to respect GitHub's 100 MB limit. Use Releases for distribution.

---

## Methodology (Brief)

- Event identification with severity threshold and 30-day isolation
- Market model estimation (250-day window)
- Event window: -5 to +5 days
- Significance testing with FDR/Bonferroni sensitivity
- Robustness checks: windows, models, subsamples

---

## Contributing

We welcome contributions. See `CONTRIBUTING.md` for guidelines.

---

## Citation

If you use this research, please cite:

```bibtex
@misc{asim2025_climate_market_efficiency,
  title        = {Climate Events and Market Efficiency: An Event Study Analysis},
  author       = {asim, meerab},
  year         = {2025},
  howpublished = {Manuscript},
  url          = {Pending},
  note         = {Preprint; figures and replication package available in repository}
}
```

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file.

---

## Contact

- Name: meerab asim
- Email: sweetmeerabasim@gmail.com
- Phone: +923495314648
- Address: house number b16 , camping ground colony , opposite to thana satar , gujranwala , punjap , pakistan , zip code : 52260
- GitHub: https://github.com/meerab/climate-market-efficiency
- Zenodo DOI: Pending