"""
Type 3 Table Extractor for 10-K Documents
Extracts tables with 99.853% width styling pattern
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


class Type3TableExtractor:
    """Extract tables with 99.853% width styling pattern"""
    
    def __init__(self):
        """Initialize the extractor"""
        self.tables_data = []
        
    def extract_type3_tables(self, html_path: str) -> List[Dict[str, Any]]:
        """
        Extract tables with exact styling pattern:
        - Parent div with margin-top:5pt and text-align:center
        - Table with width:99.853%
        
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
        
        # Find all divs with the specific style pattern
        all_divs = soup.find_all('div')
        
        for div in all_divs:
            div_style = div.get('style', '')
            
            # Check if div has the exact combination of styles we're looking for
            # Type 3: margin-top:5pt AND text-align:center (but NOT text-indent:36pt)
            if ('margin-top:5pt' in div_style and 
                'text-align:center' in div_style and
                'text-indent:36pt' not in div_style):  # Exclude Type 1 investment schedule tables
                
                # Look for tables within this div
                tables_in_div = div.find_all('table')
                
                for table in tables_in_div:
                    table_style = table.get('style', '')
                    
                    # Check for the specific width pattern (99.853%)
                    if ('width:99.853%' in table_style and 
                        'border-collapse:collapse' in table_style and
                        'display:inline-table' in table_style and
                        'margin-bottom:5pt' in table_style and
                        'vertical-align:text-bottom' in table_style):
                        
                        # Check if this is a substantial table (not just a footnote table)
                        rows = table.find_all('tr')
                        if len(rows) > 5:  # Only extract tables with more than 5 rows
                            logger.info(f"Found Type 3 table #{table_count + 1} with {len(rows)} rows")
                            logger.debug(f"Table style: {table_style[:100]}...")
                            
                            # Extract table data
                            table_data = self.parse_table(table, table_count)
                            if table_data:
                                extracted_tables.append(table_data)
                                table_count += 1
        
        logger.info(f"Extracted {table_count} Type 3 tables")
        return extracted_tables
    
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
            
            # Extract title from first non-empty cell or nearby text
            title = self.extract_table_title(table, rows, table_index)
            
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
    
    def extract_table_title(self, table, rows, table_index: int) -> str:
        """
        Extract title from table content or context
        
        Args:
            table: BeautifulSoup table element
            rows: Parsed table rows
            table_index: Index of the table
            
        Returns:
            Title string
        """
        # Check if first row contains a title
        if rows and rows[0]:
            first_cell = str(rows[0][0]).strip()
            if first_cell and len(first_cell) > 3:  # Has meaningful text
                # Clean up the title
                title = re.sub(r'\s+', ' ', first_cell)[:100]
                if title:
                    return title
        
        # Look for bold or header text near the table
        prev = table.find_previous(['b', 'strong', 'h1', 'h2', 'h3', 'h4', 'p'])
        if prev:
            text = prev.get_text(strip=True)
            if text and len(text) < 200:
                return text[:100]
        
        return f"Type3_Table_{table_index}"
    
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
                safe_title = re.sub(r'[^\w\s-]', '', table['title'])
                safe_title = re.sub(r'[-\s]+', '-', safe_title)[:80]
                filename = f"{table['index']}_{safe_title}.csv"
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
        
        json_file = output_path / "type3_tables.json"
        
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
            f.write("TYPE 3 TABLES EXTRACTION SUMMARY\n")
            f.write("="*50 + "\n\n")
            f.write(f"Total tables extracted: {len(tables)}\n\n")
            
            for table in tables:
                f.write(f"Table {table['index']}:\n")
                f.write(f"  Title: {table['title']}\n")
                f.write(f"  Dimensions: {table['num_rows']} rows x {table['num_cols']} columns\n")
                f.write(f"  Style (first 100 chars): {table['style'][:100]}...\n")
                f.write("\n")
        
        logger.info(f"Saved summary: {summary_file}")


def main():
    """Main function for command-line usage"""
    import sys
    
    if len(sys.argv) < 2:
        print("\n" + "="*50)
        print("TYPE 3 TABLE EXTRACTOR FOR 10-K DOCUMENTS")
        print("="*50)
        print("\nExtracts tables with specific styling:")
        print("  - Parent div with margin-top:5pt AND text-align:center")
        print("  - Table with width:99.853%")
        print("  - border-collapse:collapse")
        print("  - display:inline-table")
        print("\nUsage:")
        print("  python type3_table_extractor.py <html_file> [output_dir]")
        print("\nExample:")
        print("  python type3_table_extractor.py arcc-20241231.htm")
        sys.exit(1)
    
    html_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "type3_tables_output"
    
    if not os.path.exists(html_file):
        print(f"Error: File not found: {html_file}")
        sys.exit(1)
    
    # Create extractor and process file
    extractor = Type3TableExtractor()
    tables = extractor.extract_type3_tables(html_file)
    
    if tables:
        # Save results
        csv_files = extractor.save_to_csv(tables, output_dir)
        json_file = extractor.save_to_json(tables, output_dir)
        extractor.save_summary(tables, output_dir)
        
        print("\n" + "="*50)
        print("EXTRACTION COMPLETE")
        print("="*50)
        print(f"Tables extracted: {len(tables)}")
        print(f"Output directory: {output_dir}")
        print(f"CSV files created: {len(csv_files)}")
        print(f"JSON file: {json_file}")
        print("\nThese are Type 3 tables with:")
        print("  - width:99.853% styling")
        print("  - text-align:center in parent div")
    else:
        print("\nNo Type 3 tables found matching the criteria.")
        print("Looking for tables with:")
        print("  - Parent div with margin-top:5pt AND text-align:center")
        print("  - Table width of 99.853%")


if __name__ == "__main__":
    main()
