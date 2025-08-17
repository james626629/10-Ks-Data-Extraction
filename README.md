# 10-K Financial Table Extractor

A Python tool for extracting financial tables from SEC 10-K HTML filings. This tool specifically targets tables such as:
- Consolidated Schedule of Investments
- Fair Value Measurements
- Assets and Liabilities
- Balance Sheets
- Other financial statements

## Features

- **Automatic Table Detection**: Identifies financial tables based on keywords and content analysis
- **Multiple Output Formats**: Export to CSV files, JSON, or both
- **Batch Processing**: Process multiple HTML files at once
- **Robust Parsing**: Handles variations in HTML structure and formatting
- **Consolidated Output**: Creates a single JSON file with all extracted data
- **Summary Reports**: Generates extraction summaries with table metadata

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Method 1: Interactive Mode (Recommended for beginners)

Run the batch processor in interactive mode:

```bash
python batch_processor.py --interactive
```

The program will guide you through:
1. Selecting the input directory containing HTML files
2. Choosing the output directory
3. Selecting output format (CSV, JSON, or both)

### Method 2: Command Line - Batch Processing

Process all HTML files in a directory:

```bash
python batch_processor.py --input-dir "path/to/html/files" --output-dir "output" --format both
```

Options:
- `--input-dir`: Directory containing HTML files
- `--output-dir`: Where to save extracted data (default: "output")
- `--format`: Output format - csv, json, or both (default: both)

### Method 3: Process Specific Files

Process individual files:

```bash
python extractor.py file1.html file2.htm file3.html --output-dir output --format both
```

## Output Structure

The tool creates an organized output structure:

```
output/
├── csv/
│   ├── file1_0_CONSOLIDATED-SCHEDULE-OF-INVESTMENTS.csv
│   ├── file1_1_FAIR-VALUE-MEASUREMENTS.csv
│   ├── file2_0_ASSETS-AND-LIABILITIES.csv
│   └── extraction_summary.csv
└── consolidated_tables.json
```

### CSV Output
- Individual CSV files for each extracted table
- Filename format: `{source_file}_{table_index}_{table_title}.csv`
- Summary CSV with metadata about all extracted tables

### JSON Output
- Single consolidated JSON file containing all extracted tables
- Includes metadata such as extraction date and source files
- Structured format for easy programmatic access

## Example Python Usage

```python
from extractor import Table10KExtractor

# Create extractor instance
extractor = Table10KExtractor(output_format='both')

# Process files
file_paths = ['file1.html', 'file2.htm']
outputs = extractor.extract_and_save(file_paths, 'output')

# Access results
print(f"CSV files created: {outputs['csv']}")
print(f"JSON file: {outputs['json']}")
```

## Table Detection Logic

The extractor identifies tables using:

1. **Keyword Matching**: Searches for specific financial terms in table headers and content
2. **Content Analysis**: Analyzes table content for financial indicators
3. **Structure Recognition**: Identifies common patterns in financial table HTML

Target keywords include:
- Consolidated Schedule of Investments
- Fair Value Measurements
- Assets and Liabilities
- Balance Sheet
- Financial Statement
- And more...

## Handling Large Batches

For processing large numbers of files:

1. Place all HTML files in a single directory
2. Use batch processor: `python batch_processor.py --input-dir "your_directory"`
3. Monitor progress through console logs
4. Check the summary CSV for extraction statistics

## Troubleshooting

### Common Issues

1. **No tables extracted**
   - Verify HTML files contain financial tables
   - Check if tables use non-standard HTML structure
   - Review log output for specific errors

2. **Encoding errors**
   - The tool handles UTF-8 and common encodings
   - Files with unusual encodings may need preprocessing

3. **Memory issues with large files**
   - Process files in smaller batches
   - Consider increasing system memory allocation

### Logging

The tool provides detailed logging:
- INFO: Normal operations and progress
- WARNING: Non-critical issues (e.g., skipped files)
- ERROR: Critical errors requiring attention

## Customization

### Adding Custom Keywords

Edit the `target_table_keywords` list in `extractor.py`:

```python
self.target_table_keywords = [
    'CONSOLIDATED SCHEDULE OF INVESTMENTS',
    'YOUR CUSTOM KEYWORD',
    # Add more keywords here
]
```

### Adjusting Detection Sensitivity

Modify the `_is_financial_table` method to adjust detection threshold:

```python
# Change the minimum keyword count (default: 3)
return keyword_count >= 3  # Adjust this number
```

## Requirements

- Python 3.7+
- beautifulsoup4
- pandas
- lxml
- html5lib

## License

This tool is provided as-is for data extraction purposes. Ensure compliance with SEC regulations and terms of use when processing financial documents.

## Support

For issues or questions:
1. Check the logs for detailed error messages
2. Verify HTML file format and structure
3. Ensure all dependencies are installed correctly

## Notes

- The tool is optimized for SEC 10-K filings but may work with other financial HTML documents
- Large files may take time to process; progress is shown in console
- Always verify extracted data accuracy for critical applications
