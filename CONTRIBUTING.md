# Contributing to Climate Market Efficiency Research

Thank you for your interest in contributing to this research project! This document provides guidelines for contributing to the Climate Events and Market Efficiency study.

## 🤝 How to Contribute

### Reporting Issues
- Use the GitHub issue tracker
- Provide detailed description of the problem
- Include steps to reproduce if applicable
- Attach relevant data or code snippets

### Suggesting Enhancements
- Open a GitHub issue with "Enhancement" label
- Describe the proposed improvement
- Explain the potential benefits
- Provide implementation suggestions if possible

### Code Contributions
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## 📋 Development Guidelines

### Code Style
- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and single-purpose

### Testing
- Write tests for new functionality
- Ensure existing tests continue to pass
- Aim for high test coverage
- Use descriptive test names

### Documentation
- Update README.md if needed
- Add docstrings to new functions
- Update comments for complex logic
- Include examples in docstrings

## 🔬 Research Contributions

### Data Contributions
- New climate event datasets
- Additional market data sources
- Improved data quality
- Extended time periods

### Methodological Contributions
- Alternative event study approaches
- New statistical tests
- Robustness checks
- Sensitivity analyses

### Analysis Contributions
- Additional sectors or markets
- Different event types
- Time period analysis
- Cross-country comparisons

## 📊 Data Standards

### Data Quality
- Ensure data completeness
- Validate data accuracy
- Document data sources
- Include data dictionaries

### Formatting
- Use consistent date formats
- Standardize column names
- Include metadata
- Provide data documentation

## 🚀 Getting Started

### Development Setup
```bash
# Clone the repository
git clone [Please provide GitHub repository URL]
cd climate-market-efficiency

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

**Live Dashboard**: https://climate-market-efficiency.streamlit.app/ - Test your changes on the live dashboard

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_event_study.py
```

## 📝 Pull Request Process

1. **Fork and Clone**: Fork the repository and clone your fork
2. **Create Branch**: Create a feature branch for your changes
3. **Make Changes**: Implement your changes with proper tests
4. **Test**: Ensure all tests pass and code follows style guidelines
5. **Document**: Update documentation as needed
6. **Submit**: Create a pull request with a clear description

### Pull Request Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Data addition
- [ ] Analysis enhancement

## Testing
- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] All existing tests still pass

## Documentation
- [ ] README updated if needed
- [ ] Code documented
- [ ] Comments added for complex logic
```

## 🎯 Research Standards

### Reproducibility
- All code should be reproducible
- Include random seeds where appropriate
- Document all parameters
- Provide clear instructions

### Transparency
- Open source all code
- Share data when possible
- Document methodology clearly
- Acknowledge limitations

### Quality
- Peer review all contributions
- Validate results independently
- Test edge cases
- Ensure statistical rigor

## 📞 Contact

For questions about contributing:
- **Email**: sweetmeerabasim@gmail.com
- **GitHub Issues**: Use the issue tracker
- **Discussions**: Use GitHub Discussions for general questions

## 🙏 Recognition

Contributors will be:
- Listed in the acknowledgments
- Mentioned in the paper (if applicable)
- Credited in the repository
- Invited to co-author if significant contribution

Thank you for contributing to climate-finance research! 🌍📈
