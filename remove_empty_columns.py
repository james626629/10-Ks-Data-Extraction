import os
import csv
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def remove_empty_columns_from_csv(file_path):
    """Remove empty columns from a CSV file"""
    try:
        # Read the CSV file
        with open(file_path, 'r', encoding='utf-8-sig', newline='') as infile:
            reader = csv.reader(infile)
            data = list(reader)
        
        if not data:
            logging.warning(f"Empty file: {file_path}")
            return False
        
        # Find the maximum number of columns
        max_cols = max(len(row) for row in data)
        
        # Pad all rows to have the same number of columns
        for row in data:
            while len(row) < max_cols:
                row.append('')
        
        # Identify non-empty columns
        non_empty_cols = []
        for col_idx in range(max_cols):
            # Check if any cell in this column is non-empty
            if any(row[col_idx].strip() for row in data):
                non_empty_cols.append(col_idx)
        
        # If no columns would be removed, skip
        if len(non_empty_cols) == max_cols:
            logging.debug(f"No empty columns found in: {file_path}")
            return False
        
        # Filter data to keep only non-empty columns
        filtered_data = []
        for row in data:
            filtered_row = [row[col_idx] for col_idx in non_empty_cols]
            filtered_data.append(filtered_row)
        
        # Write the filtered data back to the file
        with open(file_path, 'w', encoding='utf-8', newline='') as outfile:
            writer = csv.writer(outfile)
            writer.writerows(filtered_data)
        
        logging.info(f"Removed {max_cols - len(non_empty_cols)} empty columns from: {file_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error processing {file_path}: {str(e)}")
        return False

def process_directory(directory):
    """Process all CSV files in a directory"""
    dir_path = Path(directory)
    if not dir_path.exists():
        logging.warning(f"Directory does not exist: {directory}")
        return 0
    
    csv_files = list(dir_path.glob("*.csv"))
    if not csv_files:
        logging.info(f"No CSV files found in: {directory}")
        return 0
    
    processed_count = 0
    for csv_file in csv_files:
        if remove_empty_columns_from_csv(csv_file):
            processed_count += 1
    
    logging.info(f"Processed {processed_count}/{len(csv_files)} files in {directory}")
    return processed_count

def main():
    """Main function to process all extraction directories"""
    
    # List of directories to process
    directories = [
        "type4_tables_filtered",
        "type3_tables_output",
        "type2_tables_output",
        "commitment_tables_output_type 2",
        "extracted_output",
        "investment_schedules_output"
    ]
    
    print("\n" + "="*60)
    print("REMOVING EMPTY COLUMNS FROM EXTRACTED CSV FILES")
    print("="*60)
    
    total_processed = 0
    
    for directory in directories:
        print(f"\nProcessing directory: {directory}")
        count = process_directory(directory)
        total_processed += count
    
    print("\n" + "="*60)
    print("CLEANUP COMPLETE")
    print("="*60)
    print(f"Total files processed: {total_processed}")
    print("Empty columns have been removed from all CSV files")

if __name__ == "__main__":
    main()
