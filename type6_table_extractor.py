import sys
import os
from bs4 import BeautifulSoup
import csv
import json
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def extract_type6_tables(html_file):
    """
    Extract Type 6 tables with specific styling:
    - Parent div with style="padding-right:-9pt;text-align:center"
    - Table with width:100.000% (exact match)
    """
    logging.info(f"Processing file: {html_file}")
    
    with open(html_file, 'r', encoding='utf-8') as file:
        soup = BeautifulSoup(file, 'html.parser')
    
    type6_tables = []
    table_counter = 0
    
    # Find all divs with padding-right:-9pt and text-align:center
    divs = soup.find_all('div', style=lambda value: value and 'padding-right:-9pt' in value and 'text-align:center' in value)
    
    for div in divs:
        # Look for tables within these divs
        tables = div.find_all('table', style=lambda value: value and 'width:100.000%' in value)
        
        for table in tables:
            # Check that the table has the exact styling we want
            table_style = table.get('style', '')
            
            # Must have width:100.000% (exact match with three decimal places)
            if 'width:100.000%' not in table_style:
                continue
            
            # Should have the standard table styling attributes
            if 'border-collapse:collapse' not in table_style:
                continue
            if 'display:inline-table' not in table_style:
                continue
                
            table_counter += 1
            logging.info(f"Found Type 6 table #{table_counter}")
            
            # Extract table data
            table_data = []
            rows = table.find_all('tr')
            
            for row in rows:
                cells = row.find_all(['td', 'th'])
                row_data = []
                for cell in cells:
                    # Get text content
                    text = cell.get_text(strip=True)
                    row_data.append(text)
                table_data.append(row_data)
            
            # Remove empty columns
            if table_data:
                # Find the maximum number of columns
                max_cols = max(len(row) for row in table_data)
                
                # Pad all rows to have the same number of columns
                for row in table_data:
                    while len(row) < max_cols:
                        row.append('')
                
                # Identify non-empty columns
                non_empty_cols = []
                for col_idx in range(max_cols):
                    # Check if this column has meaningful content
                    has_content = False
                    for row in table_data:
                        if col_idx < len(row):
                            cell = row[col_idx].strip()
                            # Check if cell has actual content (not just empty or punctuation)
                            if cell and not all(c in ',.;:- ' for c in cell):
                                has_content = True
                                break
                    
                    if has_content:
                        non_empty_cols.append(col_idx)
                
                # Filter data to keep only non-empty columns
                if non_empty_cols:
                    filtered_data = []
                    for row in table_data:
                        filtered_row = [row[col_idx] for col_idx in non_empty_cols]
                        filtered_data.append(filtered_row)
                    table_data = filtered_data
                    
                    logging.info(f"  Removed {max_cols - len(non_empty_cols)} empty columns from table #{table_counter}")
            
            type6_tables.append({
                'table_number': table_counter,
                'title': f'Type6_Table_{table_counter}',
                'data': table_data,
                'style': table_style[:200] if table_style else '',
                'parent_style': div.get('style', '')[:200] if div else ''
            })
    
    logging.info(f"Extracted {len(type6_tables)} Type 6 tables")
    return type6_tables

def save_tables_to_csv(tables, output_dir):
    """Save extracted tables to CSV files"""
    os.makedirs(output_dir, exist_ok=True)
    
    for i, table in enumerate(tables):
        filename = f"{i}_Type6_Table_{table['table_number']}.csv"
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
    
    json_filepath = os.path.join(output_dir, 'type6_tables.json')
    with open(json_filepath, 'w', encoding='utf-8') as jsonfile:
        json.dump(json_data, jsonfile, indent=2, ensure_ascii=False)
    
    logging.info(f"Saved JSON: {json_filepath}")

def save_summary(tables, output_dir):
    """Save a summary of extracted tables"""
    os.makedirs(output_dir, exist_ok=True)
    
    summary_filepath = os.path.join(output_dir, 'extraction_summary.txt')
    with open(summary_filepath, 'w', encoding='utf-8') as f:
        f.write("TYPE 6 TABLES EXTRACTION SUMMARY\n")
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
        print("Usage: python type6_table_extractor.py <html_file>")
        sys.exit(1)
    
    html_file = sys.argv[1]
    if not os.path.exists(html_file):
        print(f"Error: File '{html_file}' not found")
        sys.exit(1)
    
    # Extract tables
    tables = extract_type6_tables(html_file)
    
    if not tables:
        print("No Type 6 tables found with the specified styling")
        print("Looking for:")
        print("  - Parent div with padding-right:-9pt;text-align:center")
        print("  - Table with width:100.000% (exact match)")
        return
    
    # Save to files
    output_dir = 'type6_tables_output'
    save_tables_to_csv(tables, output_dir)
    save_tables_to_json(tables, output_dir)
    save_summary(tables, output_dir)
    
    print("\n" + "=" * 50)
    print("EXTRACTION COMPLETE")
    print("=" * 50)
    print(f"Tables extracted: {len(tables)}")
    print(f"Output directory: {output_dir}")
    print(f"CSV files created: {len(tables)}")
    print(f"JSON file: {os.path.join(output_dir, 'type6_tables.json')}")
    print("\nThese are Type 6 tables with:")
    print("  - Parent div with padding-right:-9pt;text-align:center")
    print("  - Table width:100.000% (exact match)")

if __name__ == "__main__":
    main()
