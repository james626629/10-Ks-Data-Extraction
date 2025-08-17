"""
Specialized Table Extractor for 10-K Documents
Extracts tables based on specific style attributes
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


class StyledTableExtractor:
    """Extract tables with specific styling from HTML documents"""
    
    def __init__(self):
        """Initialize the extractor"""
        self.tables_data = []
        
    def extract_styled_tables(self, html_path: str) -> List[Dict[str, Any]]:
        """
        Extract tables with specific styling attributes
        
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
        
        # Find tables with specific style patterns
        # Look for tables with border-collapse:collapse and display:inline-table
        tables = soup.find_all('table')
        
        extracted_tables = []
        table_count = 0
        
        for table in tables:
            # Check if table has the style attributes we're looking for
            table_style = table.get('style', '')
            
            # Check for specific style patterns
            if ('border-collapse:collapse' in table_style and 
                'display:inline-table' in table_style):
                
                logger.info(f"Found styled table #{table_count + 1}")
                
                # Extract table data
                table_data = self.parse_table(table, table_count)
                if table_data:
                    extracted_tables.append(table_data)
                    table_count += 1
        
        logger.info(f"Extracted {table_count} styled tables")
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
                    
                    # Add cell data (repeat for colspan)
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
            
            # Try to identify a title from surrounding context
            title = self.extract_table_title(table, table_index)
            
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
    
    def extract_table_title(self, table, table_index: int) -> str:
        """
        Try to extract a title for the table from surrounding context
        
        Args:
            table: BeautifulSoup table element
            table_index: Index of the table
            
        Returns:
            Title string
        """
        # Look for parent div with text
        parent = table.parent
        if parent and parent.name == 'div':
            # Check for text before the table
            prev_sibling = parent.find_previous_sibling()
            if prev_sibling:
                text = prev_sibling.get_text(strip=True)
                if text and len(text) < 200:  # Reasonable title length
                    return text
        
        # Look for bold text or headers near the table
        prev_element = table.find_previous(['b', 'strong', 'h1', 'h2', 'h3', 'h4'])
        if prev_element:
            text = prev_element.get_text(strip=True)
            if text and len(text) < 200:
                return text
        
        return f"Styled_Table_{table_index}"
    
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
                safe_title = re.sub(r'[-\s]+', '-', safe_title)[:100]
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
        
        json_file = output_path / "styled_tables.json"
        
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


def main():
    """Main function for command-line usage"""
    import sys
    
    if len(sys.argv) < 2:
        print("\n" + "="*50)
        print("STYLED TABLE EXTRACTOR FOR 10-K DOCUMENTS")
        print("="*50)
        print("\nUsage:")
        print("  python styled_table_extractor.py <html_file> [output_dir]")
        print("\nExample:")
        print("  python styled_table_extractor.py document.html")
        print("  python styled_table_extractor.py document.html custom_output")
        print("\nThis extractor specifically targets tables with:")
        print("  - border-collapse:collapse style")
        print("  - display:inline-table style")
        sys.exit(1)
    
    html_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "styled_tables_output"
    
    if not os.path.exists(html_file):
        print(f"Error: File not found: {html_file}")
        sys.exit(1)
    
    # Create extractor and process file
    extractor = StyledTableExtractor()
    tables = extractor.extract_styled_tables(html_file)
    
    if tables:
        # Save results
        csv_files = extractor.save_to_csv(tables, output_dir)
        json_file = extractor.save_to_json(tables, output_dir)
        
        print("\n" + "="*50)
        print("EXTRACTION COMPLETE")
        print("="*50)
        print(f"Tables extracted: {len(tables)}")
        print(f"Output directory: {output_dir}")
        print(f"CSV files created: {len(csv_files)}")
        print(f"JSON file: {json_file}")
        print("\nTable Summary:")
        for table in tables:
            print(f"  - {table['title']}: {table['num_rows']} rows x {table['num_cols']} columns")
    else:
        print("\nNo styled tables found matching the criteria.")


if __name__ == "__main__":
    main()
