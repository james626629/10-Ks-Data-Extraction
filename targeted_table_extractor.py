"""
Targeted Table Extractor for Specific 10-K Tables
Extracts only the F-70 through F-76 commitment/portfolio tables
"""

import os
import re
import json
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TargetedTableExtractor:
    """Extract only specific large portfolio/commitment tables"""
    
    def __init__(self):
        """Initialize the extractor"""
        self.tables_data = []
        self.target_table_count = 0
        
    def extract_targeted_tables(self, html_path: str) -> List[Dict[str, Any]]:
        """
        Extract only specific tables that match the pattern of F-70 through F-76
        These are large tables with width:100.000% and typically 50+ rows
        
        Args:
            html_path: Path to HTML file
            
        Returns:
            List of extracted table data
        """
        logger.info(f"Processing file: {html_path}")
        
        # Read HTML file
        with open(html_path, 'r', encoding='utf-8', errors='ignore') as f:
            html_content = f.read()
        
        # Parse HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        extracted_tables = []
        table_count = 0
        
        # Find all divs with margin-top:5pt
        all_divs = soup.find_all('div')
        
        for div in all_divs:
            div_style = div.get('style', '')
            
            # Check if div has margin-top:5pt (but not the investment schedule pattern)
            if ('margin-top:5pt' in div_style and 
                'text-indent:36pt' not in div_style):
                
                # Look for tables within this div
                tables_in_div = div.find_all('table')
                
                for table in tables_in_div:
                    table_style = table.get('style', '')
                    
                    # Check for tables with EXACT width:100.000%
                    if ('width:100.000%' in table_style and
                        'border-collapse:collapse' in table_style and
                        'display:inline-table' in table_style):
                        
                        # Count rows to identify large tables
                        rows = table.find_all('tr')
                        row_count = len(rows)
                        
                        # We're looking for large tables (50+ rows typically)
                        # and tables that contain portfolio company data
                        if row_count >= 40:
                            # Check if this looks like a commitment/portfolio table
                            if self.is_commitment_table(table):
                                logger.info(f"Found target table #{self.target_table_count + 1} with {row_count} rows")
                                
                                # Extract table data
                                table_data = self.parse_table(table, self.target_table_count)
                                if table_data:
                                    extracted_tables.append(table_data)
                                    self.target_table_count += 1
                                    
                                    # Stop after finding 7 tables (F-70 through F-76)
                                    if self.target_table_count >= 7:
                                        logger.info("Found all 7 target tables")
                                        return extracted_tables
        
        logger.info(f"Extracted {self.target_table_count} targeted tables")
        return extracted_tables
    
    def is_commitment_table(self, table) -> bool:
        """
        Check if this table is one of the commitment/portfolio tables
        by looking for specific keywords in the headers
        
        Args:
            table: BeautifulSoup table element
            
        Returns:
            Boolean indicating if this is a commitment table
        """
        # Get first few rows to check headers
        rows = table.find_all('tr', limit=3)
        text_content = ' '.join([row.get_text() for row in rows])
        
        # Keywords that appear in the commitment tables
        keywords = ['Portfolio Company', 'commitments', 'funded', 'unfunded', 
                   'revolving', 'delayed draw', 'LLC', 'Inc.', 'Holdings']
        
        # Check if multiple keywords are present
        matches = sum(1 for keyword in keywords if keyword in text_content)
        
        return matches >= 3  # Need at least 3 keyword matches
    
    def parse_table(self, table, table_index: int) -> Dict[str, Any]:
        """
        Parse a table element into structured data
        
        Args:
            table: BeautifulSoup table element
            table_index: Index of the table
            
        Returns:
            Dictionary containing table data
        """
        try:
            rows = []
            
            # Process all rows
            for tr in table.find_all('tr'):
                row_data = []
                
                # Process each cell in the row
                for cell in tr.find_all(['td', 'th']):
                    # Get cell text and clean it
                    cell_text = cell.get_text(strip=True)
                    
                    # Handle colspan
                    colspan = int(cell.get('colspan', 1))
                    
                    # Add cell data
                    row_data.append(cell_text)
                    
                    # Add empty cells for colspan > 1
                    for _ in range(colspan - 1):
                        row_data.append('')
                
                if row_data:  # Only add non-empty rows
                    rows.append(row_data)
            
            if not rows:
                return None
            
            # Find the maximum number of columns
            max_cols = max(len(row) for row in rows)
            
            # Pad rows to have the same number of columns
            for row in rows:
                while len(row) < max_cols:
                    row.append('')
            
            # Remove empty columns (columns where all values are empty)
            non_empty_cols = []
            for col_idx in range(max_cols):
                # Check if any cell in this column has content
                if any(row[col_idx] for row in rows):
                    non_empty_cols.append(col_idx)
            
            # Filter rows to keep only non-empty columns
            if non_empty_cols:
                cleaned_rows = []
                for row in rows:
                    cleaned_row = [row[i] for i in non_empty_cols]
                    cleaned_rows.append(cleaned_row)
                rows = cleaned_rows
                max_cols = len(non_empty_cols)
            
            # Generate title
            title = f"F-{70 + table_index}"  # F-70, F-71, etc.
            
            return {
                'index': table_index,
                'title': title,
                'rows': rows,
                'num_rows': len(rows),
                'num_cols': max_cols,
                'style': table.get('style', '')
            }
            
        except Exception as e:
            logger.error(f"Error parsing table {table_index}: {str(e)}")
            return None
    
    def save_to_csv(self, tables: List[Dict[str, Any]], output_dir: str):
        """
        Save extracted tables to CSV files
        
        Args:
            tables: List of table data
            output_dir: Output directory path
        """
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        saved_files = []
        
        for table in tables:
            try:
                # Create DataFrame from rows
                df = pd.DataFrame(table['rows'])
                
                # Generate filename
                filename = f"{table['title']}.csv"
                filepath = output_path / filename
                
                # Save to CSV
                df.to_csv(filepath, index=False, header=False, encoding='utf-8-sig')
                saved_files.append(str(filepath))
                logger.info(f"Saved: {filename}")
                
            except Exception as e:
                logger.error(f"Error saving table {table['index']}: {str(e)}")
        
        return saved_files
    
    def save_to_json(self, tables: List[Dict[str, Any]], output_dir: str):
        """
        Save extracted tables to JSON file
        
        Args:
            tables: List of table data
            output_dir: Output directory path
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        json_file = output_path / "commitment_tables.json"
        
        # Prepare data for JSON serialization
        json_data = []
        for table in tables:
            json_data.append({
                'index': table['index'],
                'title': table['title'],
                'num_rows': table['num_rows'],
                'num_cols': table['num_cols'],
                'style': table['style'],
                'data': table['rows']
            })
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved JSON: {json_file}")
        return str(json_file)
    
    def save_summary(self, tables: List[Dict[str, Any]], output_dir: str):
        """
        Save a summary of extracted tables
        
        Args:
            tables: List of table data
            output_dir: Output directory path
        """
        output_path = Path(output_dir)
        summary_file = output_path / "extraction_summary.txt"
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("COMMITMENT TABLES EXTRACTION SUMMARY (F-70 through F-76)\n")
            f.write("="*60 + "\n\n")
            f.write(f"Total tables extracted: {len(tables)}\n\n")
            
            for table in tables:
                f.write(f"Table: {table['title']}\n")
                f.write(f"  Dimensions: {table['num_rows']} rows x {table['num_cols']} columns\n")
                f.write("\n")
        
        logger.info(f"Saved summary: {summary_file}")


def main():
    """Main function for command-line usage"""
    import sys
    
    if len(sys.argv) < 2:
        print("\n" + "="*60)
        print("TARGETED TABLE EXTRACTOR (F-70 through F-76)")
        print("="*60)
        print("\nExtracts only the commitment/portfolio tables:")
        print("  - Tables with 40+ rows")
        print("  - Tables with width:100.000%")
        print("  - Tables containing portfolio company commitment data")
        print("\nUsage:")
        print("  python targeted_table_extractor.py <html_file> [output_dir]")
        print("\nExample:")
        print("  python targeted_table_extractor.py arcc-20241231.htm")
        sys.exit(1)
    
    html_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "commitment_tables_output"
    
    if not os.path.exists(html_file):
        print(f"Error: File not found: {html_file}")
        sys.exit(1)
    
    # Create extractor and process file
    extractor = TargetedTableExtractor()
    tables = extractor.extract_targeted_tables(html_file)
    
    if tables:
        # Save results
        csv_files = extractor.save_to_csv(tables, output_dir)
        json_file = extractor.save_to_json(tables, output_dir)
        extractor.save_summary(tables, output_dir)
        
        print("\n" + "="*60)
        print("EXTRACTION COMPLETE")
        print("="*60)
        print(f"Tables extracted: {len(tables)}")
        print(f"Output directory: {output_dir}")
        print(f"CSV files created: {len(csv_files)}")
        print(f"JSON file: {json_file}")
        print("\nExtracted commitment tables F-70 through F-76:")
        for table in tables:
            print(f"  - {table['title']}: {table['num_rows']} rows x {table['num_cols']} columns")
    else:
        print("\nNo matching commitment tables found.")
        print("Looking for tables with:")
        print("  - 40+ rows")
        print("  - Portfolio company data")
        print("  - width:100.000% styling")


if __name__ == "__main__":
    main()
