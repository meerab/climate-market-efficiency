# Methodology Documentation

**Live Dashboard**: https://climate-market-efficiency.streamlit.app/ - Explore interactive methodology and analysis results

## 📈 **COMPREHENSIVE GLOBAL FIGURE GENERATION**

### **Global Regional Analysis (2000-2025)**

Our analysis includes comprehensive figures covering USA, EU, and Asian markets over the full 2000-2025 period:

#### **Global Regional Comparison Figures**
- **USA vs EU**: Direct comparison of event patterns, severity, and timelines
- **EU vs Asia**: Comparison between European and Asian climate event patterns
- **USA vs Asia**: Analysis of US comprehensive reporting vs Asian selective disaster reporting
- **Combined Regional Analysis**: Comprehensive view of all three regions together
- **Regional Summary Dashboard**: Multi-panel dashboard with key statistics and patterns
- **Market Response Analysis**: Analysis of market reactions across all three regions

#### **Data Coverage by Region**
- **USA**: 1,554,063 events (2000-2025) - Comprehensive NOAA reporting of all weather events
- **EU**: 438 events (2005-2025) - Cleaned EMDAT significant disasters after data quality improvements
- **Asia**: 4,118 events (2000-2025) - EMDAT significant disasters across major Asian countries

#### **Asian Market Coverage**
- **Japan**: NIKKEI 225, TOPIX
- **China**: Shanghai Composite, Shenzhen Component
- **South Korea**: KOSPI
- **India**: NIFTY 50, SENSEX
- **Singapore**: Straits Times Index
- **Hong Kong**: Hang Seng Index
- **Taiwan**: Taiwan Weighted
- **Australia**: ASX 200

### **Figure Generation Process**

The comprehensive figures are generated using `generate_comprehensive_figures.py`, which:

1. **Loads Data**: Processes storm events and market data for both regions
2. **Filters by Date**: Ensures coverage of the full 2000-2025 period
3. **Creates Visualizations**: Generates publication-ready figures with consistent styling
4. **Saves Outputs**: Saves figures to both `reports/figures/` and `paper/figures/` directories

### **Data Coverage**

- **USA Storm Events**: ~1.55 million records (2000-2025)
- **EU Storm Events**: ~1,372 records (2000-2025)
- **Market Data**: Daily returns for all symbols (2000-2025)
- **Event Types**: 8 categories including hurricanes, tornadoes, floods, wildfires, heat waves, droughts, wind, hail

## 📊 **EVENT STUDY METHODOLOGY**

### **Theoretical Foundation**

Event studies are a powerful tool for testing market efficiency and analyzing the impact of specific events on asset prices. Our methodology follows the standard framework established in financial economics literature.

### **Market Model Estimation**

The foundation of our event study is the market model:

```
R_i,t = α_i + β_i × R_m,t + ε_i,t
```

Where:
- **R_i,t**: Return of stock i on day t
- **R_m,t**: Return of market index (SPY) on day t
- **α_i, β_i**: Market model parameters (alpha and beta)
- **ε_i,t**: Error term

### **Estimation Window**

We use a 250-trading-day estimation window before each event to estimate market model parameters. This provides sufficient data for reliable parameter estimation while avoiding look-ahead bias.

### **Event Window**

Our primary event window is -5 to +5 days (11-day window) around each climate event. This captures both pre-event anticipation and post-event reactions.

### **Abnormal Returns Calculation**

Abnormal returns are calculated as:

```
AR_i,t = R_i,t - (α_i + β_i × R_m,t)
```

Where AR_i,t is the abnormal return for stock i on day t.

### **Statistical Testing**

We use t-tests to determine statistical significance:

```
t = AR_mean / (AR_std / √n)
```

Where:
- AR_mean: Mean abnormal return
- AR_std: Standard deviation of abnormal returns
- n: Number of observations

### **Cumulative Abnormal Returns**

Cumulative abnormal returns (CAR) are calculated over the event window:

```
CAR_i = Σ AR_i,t
```

## 🔬 **ENHANCED ANALYSIS FRAMEWORK**

### **Subsample Analysis**

We conduct subsample analysis across multiple dimensions:

#### **Event Type Analysis**
- Hurricanes vs. floods vs. tornadoes vs. wildfires
- Different climate event categories
- Sector-specific sensitivity analysis

#### **Severity Analysis**
- Low severity (5-10 score)
- Medium severity (10-20 score)
- High severity (20-40 score)
- Extreme severity (40+ score)

#### **Time Period Analysis**
- Pre-COVID (2020-2021)
- COVID-Transition (2022)
- Post-COVID (2023-2024)

### **Robustness Checks**

#### **Alternative Event Windows**
- Short window: (-3, +3) days
- Standard window: (-5, +5) days
- Long window: (-7, +7) days
- Extended window: (-10, +10) days

#### **Alternative Estimation Windows**
- Short: 180 trading days
- Standard: 250 trading days
- Long: 300 trading days
- Extended: 365 trading days

#### **Alternative Market Models**
- Market model (baseline)
- CAPM model
- Fama-French three-factor model
- Fama-French five-factor model

### **Statistical Enhancements**

#### **Multiple Testing Correction**
- Bonferroni correction for multiple tests (markets × windows × regions)
- False Discovery Rate (FDR) correction
- Family-wise error rate control
- Note: XLE and EU (EZU, VGK) event-day effects remain significant after Bonferroni and FDR adjustments; adjusted p-values are reported in supplementary tables.

#### **Heteroscedasticity**
- Robust standard errors
- White's heteroscedasticity-consistent standard errors
- Newey-West standard errors for autocorrelation
  
Note: The robust covariance calculations can emit benign runtime warnings when sample counts are low at specific relative days; these do not affect the reported p-values which are computed with robust formulas.

#### **Outlier Analysis**
- Winsorization at 1% and 5% levels
- Robust regression methods
- Influence diagnostics
  
In this project, 12 missing severity scores were imputed using event-type means and high outliers were capped to realistic ranges per data_cleaning_report.json.

## 📊 **DATA PROCESSING METHODOLOGY**

### **Data Collection**

#### **Climate Events Data**
- Source: NOAA Storm Events Database
- Selection criteria: Severity score ≥ 5.0
- Quality control: Manual verification of event dates
- Event isolation: No overlapping events within 30 days

#### **Market Data**
- Source: Yahoo Finance
- Symbols: XLE (Energy), SPY (Market), QQQ (Technology)
- Frequency: Daily returns
- Time period: 2000–2025

> Regional comparability note: Reported event counts are not directly comparable across USA, EU, and Asia due to differences in event collection methodologies (NOAA comprehensive weather logs vs. EMDAT significant disasters). We avoid inference based on raw frequency differences across regions.

#### **Additional Data**
- NASA climate data for temperature/precipitation
- GDELT news data for climate coverage
- Economic indicators (VIX, interest rates)

### **Data Quality Control**

#### **Missing Data Handling**
- Forward-fill for minor gaps
- Exclusion for major gaps
- Imputation for critical variables

#### **Outlier Detection**
- Statistical outlier detection (3-sigma rule)
- Economic outlier detection (extreme returns)
- Manual verification of extreme values

#### **Data Validation**
- Cross-validation with multiple sources
- Consistency checks across datasets
- Temporal alignment verification

### **Sample Selection**

#### **Event Selection Criteria**
1. **Severity threshold**: Events with severity score ≥ 5.0
2. **Data availability**: Sufficient market data for event window
3. **Event isolation**: No overlapping events within 30 days
4. **Quality control**: Manual verification of event dates and types

#### **Final Sample**
**Universe vs. Analyzed Sample**
- **Raw universe (US)**: ~1,554,063 storm-event records (2000–2025)
- **Analyzed sample**: 250 events after applying selection criteria
- **Rationale**: Focus on high-severity, non-overlapping events with adequate data to isolate effects and ensure statistical validity
- **Audit trail**: See `data/processed/documentation_consistency.json` and `data/processed/*period*.csv` for logged counts and periods

#### **Final Sample**
- **250 valid events** after quality control and isolation
- **Event types**: Hurricanes, floods, tornadoes, wildfires, heat waves
- **Time period**: 2000–2025 (26 years)
- **Geographic coverage**: United States

## 📈 **STATISTICAL METHODOLOGY**

### **Significance Testing**

#### **Primary Tests**
- t-tests for mean abnormal returns
- Non-parametric tests (Wilcoxon signed-rank)
- Bootstrap tests for robustness

#### **Multiple Testing**
- Bonferroni correction for multiple comparisons
- False Discovery Rate (FDR) control
- Family-wise error rate management

#### **Power Analysis**
- Sample size calculations
- Effect size estimation
- Statistical power assessment

### **Robustness Testing**

#### **Alternative Specifications**
- Different event windows
- Alternative estimation windows
- Various market models
- Different statistical tests

#### **Sensitivity Analysis**
- Parameter sensitivity
- Model specification tests
- Outlier sensitivity
- Sample sensitivity

### **Model Validation**

#### **Market Model Quality**
- R-squared statistics
- Residual analysis
- Autocorrelation tests
- Heteroscedasticity tests

#### **Event Study Assumptions**
- Independence of events
- Stationarity of returns
- Normality of residuals
- Homoscedasticity

## 🔍 **QUALITY ASSURANCE**

### **Code Quality**

#### **Development Standards**
- PEP 8 compliance
- Comprehensive documentation
- Unit testing
- Integration testing

#### **Version Control**
- Git version control
- Branch management
- Commit standards
- Code review process

### **Statistical Rigor**

#### **Methodological Standards**
- Proper significance testing
- Multiple testing correction
- Robustness checks
- Sensitivity analysis

#### **Reproducibility**
- Complete replication package
- Detailed documentation
- Version control
- Dependency management

### **Documentation Standards**

#### **Code Documentation**
- Function docstrings
- Inline comments
- README files
- API documentation

#### **Research Documentation**
- Methodology description
- Data documentation
- Results interpretation
- Limitations discussion

## 🚀 **IMPLEMENTATION DETAILS**

### **Software Architecture**

#### **Modular Design**
- Separate modules for data collection
- Independent analysis modules
- Utility functions
- Visualization tools

#### **Error Handling**
- Comprehensive error checking
- Graceful failure handling
- Logging and debugging
- User-friendly error messages

### **Performance Optimization**

#### **Computational Efficiency**
- Vectorized operations
- Memory management
- Parallel processing
- Caching strategies

#### **Scalability**
- Modular architecture
- Configurable parameters
- Batch processing
- Resource management

### **User Interface**

#### **Command Line Interface**
- Clear command structure
- Help documentation
- Error messages
- Progress indicators

#### **Jupyter Notebooks**
- Interactive analysis
- Visualization
- Documentation
- Reproducibility

## 📋 **VALIDATION PROCEDURES**

### **Data Validation**

#### **Source Verification**
- Cross-validation with multiple sources
- Consistency checks
- Temporal alignment
- Quality metrics

#### **Sample Validation**
- Representativeness checks
- Bias assessment
- Coverage analysis
- Quality control

### **Methodology Validation**

#### **Statistical Validation**
- Assumption testing
- Model diagnostics
- Robustness checks
- Sensitivity analysis

#### **Reproducibility Validation**
- Independent replication
- Cross-platform testing
- Version compatibility
- Documentation verification

### **Results Validation**

#### **Statistical Validation**
- Significance testing
- Effect size assessment
- Confidence intervals
- Robustness confirmation

#### **Economic Validation**
- Economic significance
- Theoretical consistency
- Policy implications
- Practical applications

---

