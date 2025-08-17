import os
import shutil
import json
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def filter_type5_tables():
    """Keep only Type 5 table 2"""
    
    source_dir = "type5_tables_output"
    target_dir = "type5_tables_filtered"
    
    # Create target directory if it doesn't exist
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir)
    
    logging.info("Filtering to keep only table 2")
    
    # Copy only the second table (index 1)
    source_file = os.path.join(source_dir, "1_Type5_Table_2.csv")
    if os.path.exists(source_file):
        # Rename it as table 1 in the filtered output
        target_file = os.path.join(target_dir, "1_Type5_Table_1.csv")
        shutil.copy2(source_file, target_file)
        logging.info(f"Copied table 2 as table 1")
    else:
        logging.error(f"File not found: {source_file}")
        return 0
    
    # Filter the JSON file if it exists
    json_file = os.path.join(source_dir, "type5_tables.json")
    if os.path.exists(json_file):
        with open(json_file, 'r') as f:
            all_data = json.load(f)
        
        # Keep only table 2 (index 1 in the array)
        if isinstance(all_data, list) and len(all_data) > 1:
            filtered_data = [all_data[1]]  # Keep only the second table
            # Renumber it as table 1
            filtered_data[0]["table_number"] = 1
            filtered_data[0]["title"] = "Type5_Table_1"
        else:
            logging.error("JSON file doesn't contain expected data structure")
            return 0
        
        # Save filtered JSON
        target_json = os.path.join(target_dir, "type5_tables.json")
        with open(target_json, 'w') as f:
            json.dump(filtered_data, f, indent=2)
        logging.info("Saved filtered JSON with 1 table")
    
    # Create a new summary
    summary_file = os.path.join(target_dir, "extraction_summary.txt")
    with open(summary_file, 'w') as f:
        f.write("TYPE 5 TABLES EXTRACTION SUMMARY (FILTERED)\n")
        f.write("=" * 50 + "\n\n")
        f.write("Total tables kept: 1\n")
        f.write("Original table: Table 2 from initial extraction\n\n")
        
        # Read original summary for table 2 details
        original_summary = os.path.join(source_dir, "extraction_summary.txt")
        if os.path.exists(original_summary):
            with open(original_summary, 'r') as orig:
                lines = orig.readlines()
                
            # Find Table 2 section
            for i, line in enumerate(lines):
                if line.strip() == "Table 2:":
                    f.write("Table 1:\n")
                    # Copy the details but update title
                    j = i + 1
                    while j < len(lines) and not lines[j].startswith("Table "):
                        if "Title:" in lines[j]:
                            f.write("  Title: Type5_Table_1\n")
                        else:
                            f.write(lines[j])
                        j += 1
                        if j < len(lines) and lines[j].strip() == "":
                            break
                    break
    
    logging.info(f"Filtered table saved to '{target_dir}' directory")
    
    return 1

if __name__ == "__main__":
    print("\n" + "="*50)
    print("FILTERING TYPE 5 TABLES")
    print("="*50)
    print("Keeping only table 2...")
    
    count = filter_type5_tables()
    
    print("\n" + "="*50)
    print("FILTERING COMPLETE")
    print("="*50)
    print(f"Tables kept: {count}")
    print(f"Output directory: type5_tables_filtered")
    if count > 0:
        print(f"CSV file: 1_Type5_Table_1.csv")
