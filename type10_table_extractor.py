import sys
import os
from bs4 import BeautifulSoup
import csv
import json
import logging
from pathlib import Path
import re

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def extract_type10_tables(html_file):
    """
    Extract Type 10 tables with specific styling:
    - Parent div with style="text-align:center"
    - Table with width:99.027% (exact match)
    """
    logging.info(f"Processing file: {html_file}")
    
    with open(html_file, 'r', encoding='utf-8') as file:
        soup = BeautifulSoup(file, 'html.parser')
    
    type10_tables = []
    table_counter = 0
    
    # Find all divs with text-align:center (but NOT with padding-left or padding-right)
    divs = soup.find_all('div', style=lambda value: value and 
                        'text-align:center' in value and 
                        'padding-left' not in value and 
                        'padding-right' not in value)
    
    logging.info(f"Found {len(divs)} potential Type 10 divs")
    
    for div in divs:
        # Look for tables within these divs with exact width:99.027%
        tables = div.find_all('table', style=lambda value: value and 'width:99.027%' in value)
        
        for table in tables:
            # Check that the table has the exact styling we want
            table_style = table.get('style', '')
            
            # Must have width:99.027% (exact match)
            if 'width:99.027%' not in table_style:
                continue
            
            # Should have the standard table styling attributes
            if 'border-collapse:collapse' not in table_style:
                continue
            if 'display:inline-table' not in table_style:
                continue
                
            table_counter += 1
            logging.info(f"Found Type 10 table #{table_counter}")
            
            # Only process first 27 tables
            if table_counter > 27:
                logging.info(f"  Skipping table #{table_counter} (only extracting tables 1-27)")
                continue
            
            # Extract table data with special handling for $ signs
            # First pass: extract all cells preserving structure
            raw_table_data = []
            rows = table.find_all('tr')
            
            for row in rows:
                cells = row.find_all(['td', 'th'])
                row_data = []
                
                for cell in cells:
                    text = cell.get_text(strip=True)
                    row_data.append(text)
                
                # Only process non-empty rows
                if any(cell for cell in row_data):
                    raw_table_data.append(row_data)
            
            # Second pass: combine $ signs with adjacent numbers
            table_data = []
            for row in raw_table_data:
                new_row = []
                i = 0
                while i < len(row):
                    if row[i] == '$' and i + 1 < len(row) and row[i + 1]:
                        # Check if next cell is a number
                        next_val = row[i + 1]
                        if next_val and (next_val[0].isdigit() or next_val[0] in '(-.'):
                            # Combine $ with number and skip next cell
                            new_row.append(f"${next_val}")
                            i += 2
                        else:
                            # Keep $ as is
                            new_row.append(row[i])
                            i += 1
                    else:
                        new_row.append(row[i])
                        i += 1
                
                table_data.append(new_row)
            
            # Remove completely empty columns
            if table_data:
                # Find the actual maximum number of columns
                max_cols = max(len(row) for row in table_data)
                
                # Identify non-empty columns by checking all rows
                non_empty_cols = []
                for col_idx in range(max_cols):
                    # Check if this column has any non-empty content
                    has_content = False
                    for row in table_data:
                        if col_idx < len(row) and row[col_idx]:
                            has_content = True
                            break
                    
                    if has_content:
                        non_empty_cols.append(col_idx)
                
                # Filter data to keep only non-empty columns
                if non_empty_cols:
                    filtered_data = []
                    for row in table_data:
                        filtered_row = []
                        for col_idx in non_empty_cols:
                            # Only add the cell if it exists in the original row
                            if col_idx < len(row):
                                filtered_row.append(row[col_idx])
                            else:
                                # If this row is shorter, add empty string to maintain alignment
                                filtered_row.append('')
                        filtered_data.append(filtered_row)
                    table_data = filtered_data
                    
                    logging.info(f"  Removed {max_cols - len(non_empty_cols)} empty columns from table #{table_counter}")
            
            type10_tables.append({
                'table_number': table_counter,
                'title': f'Type10_Table_{table_counter}',
                'data': table_data,
                'style': table_style[:200] if table_style else '',
                'parent_style': div.get('style', '')[:200] if div else ''
            })
    
    logging.info(f"Extracted {len(type10_tables)} Type 10 tables")
    return type10_tables

def save_tables_to_csv(tables, output_dir):
    """Save extracted tables to CSV files"""
    os.makedirs(output_dir, exist_ok=True)
    
    for i, table in enumerate(tables):
        filename = f"{i}_Type10_Table_{table['table_number']}.csv"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(table['data'])
        
        logging.info(f"Saved: {filename}")

def save_tables_to_json(tables, output_dir):
    """Save all tables to a single JSON file"""
    os.makedirs(output_dir, exist_ok=True)
    
    json_data = []
    for table in tables:
        json_data.append({
            'table_number': table['table_number'],
            'title': table['title'],
            'data': table['data'],
            'dimensions': f"{len(table['data'])} rows x {max(len(row) for row in table['data']) if table['data'] else 0} columns",
            'style': table['style'],
            'parent_style': table['parent_style']
        })
    
    json_filepath = os.path.join(output_dir, 'type10_tables.json')
    with open(json_filepath, 'w', encoding='utf-8') as jsonfile:
        json.dump(json_data, jsonfile, indent=2, ensure_ascii=False)
    
    logging.info(f"Saved JSON: {json_filepath}")

def save_summary(tables, output_dir):
    """Save a summary of extracted tables"""
    os.makedirs(output_dir, exist_ok=True)
    
    summary_filepath = os.path.join(output_dir, 'extraction_summary.txt')
    with open(summary_filepath, 'w', encoding='utf-8') as f:
        f.write("TYPE 10 TABLES EXTRACTION SUMMARY\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Total tables extracted: {len(tables)}\n\n")
        
        for table in tables:
            f.write(f"Table {table['table_number']}:\n")
            f.write(f"  Title: {table['title']}\n")
            rows = len(table['data'])
            cols = max(len(row) for row in table['data']) if table['data'] else 0
            f.write(f"  Dimensions: {rows} rows x {cols} columns\n")
            f.write(f"  Style (first 100 chars): {table['style'][:100]}...\n")
            f.write(f"  Parent style (first 100 chars): {table['parent_style'][:100]}...\n\n")
    
    logging.info(f"Saved summary: {summary_filepath}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python type10_table_extractor.py <html_file>")
        sys.exit(1)
    
    html_file = sys.argv[1]
    if not os.path.exists(html_file):
        print(f"Error: File '{html_file}' not found")
        sys.exit(1)
    
    # Extract tables
    tables = extract_type10_tables(html_file)
    
    if not tables:
        print("No Type 10 tables found with the specified styling")
        print("Looking for:")
        print("  - Parent div with text-align:center (no padding)")
        print("  - Table with width:99.027% (exact match)")
        return
    
    # Save to files
    output_dir = 'type10_tables_output'
    save_tables_to_csv(tables, output_dir)
    save_tables_to_json(tables, output_dir)
    save_summary(tables, output_dir)
    
    print("\n" + "=" * 50)
    print("EXTRACTION COMPLETE")
    print("=" * 50)
    print(f"Tables extracted: {len(tables)}")
    print(f"Output directory: {output_dir}")
    print(f"CSV files created: {len(tables)}")
    print(f"JSON file: {os.path.join(output_dir, 'type10_tables.json')}")
    print("\nThese are Type 10 tables with:")
    print("  - Parent div with text-align:center (no padding)")
    print("  - Table width:99.027% (exact match)")
    print("\nNote: Dollar signs ($) are combined with their adjacent numbers")
    print("      Empty columns are automatically removed")

if __name__ == "__main__":
    main()
