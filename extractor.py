"""
10-K Financial Table Extractor
Extract specific financial tables from SEC 10-K HTML filings
"""

import os
import re
import json
import csv
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Table10KExtractor:
    """Extract financial tables from 10-K HTML files"""
    
    def __init__(self, output_format: str = 'both'):
        """
        Initialize the extractor
        
        Args:
            output_format: 'csv', 'json', or 'both'
        """
        self.output_format = output_format
        self.target_table_keywords = [
            'CONSOLIDATED SCHEDULE OF INVESTMENTS',
            'SCHEDULE OF INVESTMENTS',
            'FAIR VALUE MEASUREMENTS',
            'CONSOLIDATED STATEMENT',
            'CONSOLIDATED BALANCE SHEET',
            'ASSETS AND LIABILITIES',
            'CAPITAL CORPORATION',
            'SUBSIDIARIES'
        ]
        
    def load_html_file(self, filepath: str) -> Optional[BeautifulSoup]:
        """Load and parse HTML file"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(content, 'html.parser')
            return soup
        except Exception as e:
            logger.error(f"Error loading file {filepath}: {e}")
            return None
    
    def identify_financial_tables(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Identify and extract financial tables from HTML"""
        tables_data = []
        
        # Find all tables in the document
        all_tables = soup.find_all('table')
        
        for table_idx, table in enumerate(all_tables):
            # Check if table contains target keywords
            table_text = table.get_text().upper()
            table_title = None
            
            # Look for table title in various places
            # Check previous siblings for title
            prev_elem = table.find_previous_sibling()
            if prev_elem:
                prev_text = prev_elem.get_text().strip().upper()
                for keyword in self.target_table_keywords:
                    if keyword in prev_text:
                        table_title = prev_text
                        break
            
            # Check if keywords are in table itself
            if not table_title:
                for keyword in self.target_table_keywords:
                    if keyword in table_text:
                        table_title = keyword
                        break
            
            # If we found a relevant table, extract it
            if table_title or self._is_financial_table(table):
                table_data = self._extract_table_data(table)
                if table_data:
                    tables_data.append({
                        'title': table_title or f"Financial Table {table_idx + 1}",
                        'data': table_data,
                        'raw_html': str(table)[:500]  # Store first 500 chars of HTML for reference
                    })
        
        return tables_data
    
    def _is_financial_table(self, table) -> bool:
        """Check if table appears to be a financial table based on content"""
        table_text = table.get_text().lower()
        
        # Financial indicators
        financial_keywords = [
            'assets', 'liabilities', 'equity', 'income', 'revenue',
            'fair value', 'investments', 'shares', 'principal',
            'interest rate', 'maturity', 'cost', 'unrealized',
            'corporation', 'subsidiary', 'consolidated'
        ]
        
        # Count how many financial keywords appear
        keyword_count = sum(1 for keyword in financial_keywords if keyword in table_text)
        
        # If multiple financial keywords found, likely a financial table
        return keyword_count >= 3
    
    def _extract_table_data(self, table) -> List[List[str]]:
        """Extract data from HTML table"""
        data = []
        
        # Extract headers
        headers = []
        header_row = table.find('thead')
        if header_row:
            for th in header_row.find_all('th'):
                headers.append(self._clean_text(th.get_text()))
        else:
            # Try to find headers in first row
            first_row = table.find('tr')
            if first_row:
                for cell in first_row.find_all(['th', 'td']):
                    headers.append(self._clean_text(cell.get_text()))
        
        if headers:
            data.append(headers)
        
        # Extract body rows
        tbody = table.find('tbody')
        rows = tbody.find_all('tr') if tbody else table.find_all('tr')
        
        for row in rows:
            row_data = []
            cells = row.find_all(['td', 'th'])
            
            for cell in cells:
                # Handle colspan and rowspan
                colspan = int(cell.get('colspan', 1))
                rowspan = int(cell.get('rowspan', 1))
                
                cell_text = self._clean_text(cell.get_text())
                row_data.append(cell_text)
                
                # Add empty cells for colspan
                for _ in range(colspan - 1):
                    row_data.append('')
            
            if row_data and any(cell.strip() for cell in row_data):
                data.append(row_data)
        
        return data
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special HTML characters
        text = text.replace('\xa0', ' ').replace('\n', ' ')
        # Strip leading/trailing whitespace
        text = text.strip()
        return text
    
    def process_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """Process multiple HTML files"""
        all_results = {
            'extraction_date': datetime.now().isoformat(),
            'files_processed': [],
            'total_tables_extracted': 0
        }
        
        for filepath in file_paths:
            logger.info(f"Processing file: {filepath}")
            
            soup = self.load_html_file(filepath)
            if not soup:
                logger.warning(f"Failed to load file: {filepath}")
                continue
            
            tables = self.identify_financial_tables(soup)
            
            file_result = {
                'filename': os.path.basename(filepath),
                'filepath': filepath,
                'tables_found': len(tables),
                'tables': tables
            }
            
            all_results['files_processed'].append(file_result)
            all_results['total_tables_extracted'] += len(tables)
            
            logger.info(f"Extracted {len(tables)} tables from {filepath}")
        
        return all_results
    
    def save_to_csv(self, results: Dict[str, Any], output_dir: str = '.'):
        """Save extracted tables to CSV files"""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        csv_files = []
        
        for file_data in results['files_processed']:
            base_filename = Path(file_data['filename']).stem
            
            for idx, table_info in enumerate(file_data['tables']):
                table_title = re.sub(r'[^\w\s-]', '', table_info['title'])
                table_title = re.sub(r'[-\s]+', '-', table_title)
                
                csv_filename = f"{base_filename}_{idx}_{table_title[:50]}.csv"
                csv_path = output_dir / csv_filename
                
                try:
                    # Convert to DataFrame for easier CSV writing
                    if table_info['data']:
                        df = pd.DataFrame(table_info['data'][1:], columns=table_info['data'][0])
                        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
                        csv_files.append(str(csv_path))
                        logger.info(f"Saved CSV: {csv_path}")
                except Exception as e:
                    logger.error(f"Error saving CSV {csv_path}: {e}")
        
        # Create a summary CSV
        summary_path = output_dir / "extraction_summary.csv"
        summary_data = []
        
        for file_data in results['files_processed']:
            for table in file_data['tables']:
                summary_data.append({
                    'Source_File': file_data['filename'],
                    'Table_Title': table['title'],
                    'Rows': len(table['data']),
                    'Columns': len(table['data'][0]) if table['data'] else 0
                })
        
        if summary_data:
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_csv(summary_path, index=False)
            logger.info(f"Saved summary CSV: {summary_path}")
        
        return csv_files
    
    def save_to_json(self, results: Dict[str, Any], output_path: str = 'extracted_tables.json'):
        """Save extracted tables to JSON file"""
        # Clean up the data for JSON serialization
        clean_results = {
            'extraction_date': results['extraction_date'],
            'total_tables_extracted': results['total_tables_extracted'],
            'files': []
        }
        
        for file_data in results['files_processed']:
            file_info = {
                'filename': file_data['filename'],
                'tables_found': file_data['tables_found'],
                'tables': []
            }
            
            for table in file_data['tables']:
                file_info['tables'].append({
                    'title': table['title'],
                    'data': table['data']
                })
            
            clean_results['files'].append(file_info)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(clean_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved JSON: {output_path}")
        return output_path
    
    def extract_and_save(self, file_paths: List[str], output_dir: str = 'output'):
        """Main method to extract tables and save in specified format"""
        # Create output directory
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        # Process files
        results = self.process_files(file_paths)
        
        outputs = {}
        
        # Save based on format preference
        if self.output_format in ['csv', 'both']:
            csv_files = self.save_to_csv(results, output_dir / 'csv')
            outputs['csv'] = csv_files
        
        if self.output_format in ['json', 'both']:
            json_file = self.save_to_json(results, output_dir / 'consolidated_tables.json')
            outputs['json'] = json_file
        
        return outputs


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Extract financial tables from 10-K HTML files')
    parser.add_argument('files', nargs='+', help='HTML files to process')
    parser.add_argument('--output-dir', default='output', help='Output directory (default: output)')
    parser.add_argument('--format', choices=['csv', 'json', 'both'], default='both',
                       help='Output format (default: both)')
    
    args = parser.parse_args()
    
    # Verify files exist
    valid_files = []
    for filepath in args.files:
        if os.path.exists(filepath):
            valid_files.append(filepath)
        else:
            logger.warning(f"File not found: {filepath}")
    
    if not valid_files:
        logger.error("No valid files to process")
        return
    
    # Create extractor and process files
    extractor = Table10KExtractor(output_format=args.format)
    outputs = extractor.extract_and_save(valid_files, args.output_dir)
    
    print("\n" + "="*50)
    print("EXTRACTION COMPLETE")
    print("="*50)
    print(f"Output directory: {args.output_dir}")
    
    if 'csv' in outputs:
        print(f"CSV files created: {len(outputs['csv'])}")
    if 'json' in outputs:
        print(f"JSON file: {outputs['json']}")


if __name__ == "__main__":
    main()
