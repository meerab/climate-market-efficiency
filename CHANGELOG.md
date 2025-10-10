# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.2] - 2025-10-07

### Added
- Repository cleanup and professionalization
- Consolidated figure directory structure
- Professional documentation (README, CHANGELOG, CONTRIBUTORS)
- Python 3.9+ compatibility
- Updated figure references for SSRN submission format
- Literature sample-size comparison in executive summary
- Power curve visualization in Appendix B
- Comprehensive grammar and spelling check
- Live dashboard URL (https://climate-market-efficiency.streamlit.app/) added to all documentation files

### Fixed
- Removed duplicate figures and unwanted files
- Fixed figure references for SSRN submission
- Updated executive summary with literature comparison
- Enhanced power analysis documentation

### Changed
- Python requirement updated to 3.9+
- Repository structure professionalized
- All figures consolidated to single directory

## [1.0.0] - 2025-10-07

### Added
- Initial release of Climate Market Efficiency Analysis
- Event study methodology implementation
- Analysis of 250 high-severity climate events (2000-2025)
- Regional analysis across US, EU, and Asian markets
- Statistical power analysis and robustness checks
- Comprehensive documentation and replication guide
- Professional repository structure

### Features
- **Data Collection**: NOAA Storm Events, EMDAT disaster database, Yahoo Finance market data
- **Analysis**: Event study methodology following MacKinlay (1997)
- **Visualization**: 12 comprehensive figures showing regional comparisons
- **Documentation**: Complete methodology, literature review, and replication guide
- **Reproducibility**: Full code and data processing pipeline

### Results
- US energy sector (XLE) shows significant negative reactions (-6 bps, p<0.001)
- EU markets show small positive reactions (+3 to +6 bps)
- Asian markets display heterogeneous responses
- Effects are statistically significant but economically unexploitable
- Regional heterogeneity challenges uniform climate risk pricing

### Technical
- Python 3.8+ compatibility
- Comprehensive test suite
- Professional documentation
- MIT license
- DOI: 10.5281/zenodo.17314885
