# Climate Events and Market Efficiency: An Event Study Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.17314885.svg)](https://doi.org/10.5281/zenodo.17314885)

## Abstract

This repository contains the code and data for the research paper "Climate Events and Market Efficiency: An Event Study Analysis" which examines market reactions to climate events using event study methodology on 250 high-severity events (2000-2025) across US, EU, and Asian markets.

**Key Findings:**
- US energy sector (XLE) shows significant negative reactions (-6 bps, p<0.001)
- EU markets show small positive reactions (+3 to +6 bps)
- Asian markets display heterogeneous responses (Japan positive, China neutral)
- Effects are statistically significant but economically unexploitable after transaction costs
- Results challenge uniform climate risk pricing and suggest regional heterogeneity

## Repository Structure

```
├── paper/
│   ├── manuscript/
│   │   └── climate_market_efficiency_paper.md  # Main paper
│   └── journal_submission/
│       └── cover_letter.md                     # Journal submission cover letter
├── reports/
│   ├── figures/                                # All figures and visualizations
│   └── *.md                                    # Regional analysis reports
├── src/                                        # Source code
├── scripts/                                    # Analysis scripts
├── notebooks/                                  # Jupyter notebooks for exploration
├── docs/                                       # Documentation
├── tests/                                      # Unit tests
└── data/                                       # Processed data (excluded from repo)
```

## Live Dashboard

**Live Dashboard**: https://climate-market-efficiency.streamlit.app/

Explore the interactive dashboard to visualize climate events, market reactions, and regional analysis results in real-time.

## Quick Start

### Prerequisites

- Python 3.9+
- 8GB RAM recommended
- 2 hours runtime for full analysis

### Installation

1. Clone the repository:
```bash
git clone https://github.com/meerab/climate-market-efficiency.git
cd climate-market-efficiency
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the analysis:
```bash
python scripts/run_full_analysis.py
```

### Data Access

- **NOAA Storm Events**: Available at https://www.ncdc.noaa.gov/stormevents/
- **EMDAT Database**: Available at https://public.emdat.be/
- **Market Data**: Yahoo Finance API (publicly available)
- **Processed Data**: Sanitized subset available in repository

## Key Results

| Market | Event-day AR (bps) | Significance | Economic Exploitability |
|--------|-------------------|--------------|------------------------|
| XLE (US Energy) | -6.0 | p<0.001 | No (transaction costs exceed returns) |
| SPY (US Broad) | 0.0 | p=0.904 | No |
| QQQ (US Tech) | 1.0 | p=0.133 | No |
| EZU (EU) | 6.0 | p<0.001 | No |
| VGK (EU) | 3.0 | p<0.001 | No |

## Methodology

- **Event Study**: Standard methodology following MacKinlay (1997)
- **Sample**: 250 high-severity climate events (2000-2025)
- **Markets**: 16 indices across US, EU, and Asia
- **Event Window**: -5 to +5 trading days
- **Estimation Window**: 250 trading days before event
- **Statistical Tests**: t-tests with FDR correction for multiple testing

## Reproducibility

All code and data processing steps are fully documented and reproducible. See `docs/04_replication_guide.md` for detailed instructions.

### Computational Requirements

- **Runtime**: ~2 hours on standard laptop
- **Memory**: 8GB RAM
- **Storage**: 2GB for processed data

## Citation

If you use this code or data in your research, please cite:

```bibtex
@article{asim2025climate,
  title={Climate Events and Market Efficiency: An Event Study Analysis},
  author={Asim, Meerab},
  journal={SSRN Working Paper},
  year={2025},
  doi={10.5281/zenodo.17314885}
}
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

- **Author**: Meerab Asim
- **Email**: sweetmeerabasim@gmail.com
- **GitHub**: [@meerab](https://github.com/meerab)

## Acknowledgments

- NOAA for storm events data
- EMDAT for disaster database
- Yahoo Finance for market data
- Open source community for analysis tools
