import os
import shutil
import json
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def filter_type4_tables():
    """Keep only Type 4 tables 1-16, remove the rest"""
    
    source_dir = "type4_tables_output"
    target_dir = "type4_tables_filtered"
    
    # Create target directory if it doesn't exist
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir)
    
    # Tables to keep (1-16, which corresponds to files 1-16)
    tables_to_keep = list(range(1, 17))  # 1 through 16
    
    logging.info(f"Filtering to keep only tables {tables_to_keep[0]} through {tables_to_keep[-1]}")
    
    # Copy selected CSV files
    copied_count = 0
    for table_num in tables_to_keep:
        source_file = os.path.join(source_dir, f"{table_num}_Type4_Table_{table_num}.csv")
        if os.path.exists(source_file):
            # Renumber the files to start from 1
            new_num = copied_count + 1
            target_file = os.path.join(target_dir, f"{new_num}_Type4_Table_{new_num}.csv")
            shutil.copy2(source_file, target_file)
            logging.info(f"Copied table {table_num} as table {new_num}")
            copied_count += 1
        else:
            logging.warning(f"File not found: {source_file}")
    
    # Filter the JSON file if it exists
    json_file = os.path.join(source_dir, "type4_tables.json")
    if os.path.exists(json_file):
        with open(json_file, 'r') as f:
            all_data = json.load(f)
        
        # Filter to keep only tables 1-16
        # Check if data is a list (tables directly) or dict with tables key
        if isinstance(all_data, list):
            # Data is a list of tables
            filtered_data = []
            for table in all_data:
                table_num = table.get("table_number", -1)
                if table_num in tables_to_keep:
                    # Renumber the table
                    new_num = tables_to_keep.index(table_num) + 1
                    table["table_number"] = new_num
                    table["title"] = f"Type4_Table_{new_num}"
                    filtered_data.append(table)
        else:
            # Data is a dict with tables and metadata
            filtered_data = {
                "tables": [],
                "metadata": all_data.get("metadata", {})
            }
            
            for table in all_data.get("tables", []):
                table_num = table.get("table_number", -1)
                if table_num in tables_to_keep:
                    # Renumber the table
                    new_num = tables_to_keep.index(table_num) + 1
                    table["table_number"] = new_num
                    table["title"] = f"Type4_Table_{new_num}"
                    filtered_data["tables"].append(table)
            
            # Update metadata
            filtered_data["metadata"]["total_tables"] = len(filtered_data["tables"])
        
        # Save filtered JSON
        target_json = os.path.join(target_dir, "type4_tables.json")
        with open(target_json, 'w') as f:
            json.dump(filtered_data, f, indent=2)
        
        tables_count = len(filtered_data) if isinstance(filtered_data, list) else len(filtered_data["tables"])
        logging.info(f"Saved filtered JSON with {tables_count} tables")
    
    # Create a new summary
    summary_file = os.path.join(target_dir, "extraction_summary.txt")
    with open(summary_file, 'w') as f:
        f.write("TYPE 4 TABLES EXTRACTION SUMMARY (FILTERED)\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Total tables kept: {copied_count}\n")
        f.write(f"Table range: 1-16 from original extraction\n\n")
        
        # Read original summary and copy relevant entries
        original_summary = os.path.join(source_dir, "extraction_summary.txt")
        if os.path.exists(original_summary):
            with open(original_summary, 'r') as orig:
                lines = orig.readlines()
                
            for i, line in enumerate(lines):
                if line.startswith("Table "):
                    try:
                        # Extract table number
                        table_num = int(line.split(":")[0].replace("Table ", ""))
                        if table_num in tables_to_keep:
                            # Write the table entry with new numbering
                            new_num = tables_to_keep.index(table_num) + 1
                            f.write(f"Table {new_num}:\n")
                            # Write the next few lines (title, dimensions, style)
                            j = i + 1
                            while j < len(lines) and not lines[j].startswith("Table "):
                                if "Title:" in lines[j]:
                                    f.write(f"  Title: Type4_Table_{new_num}\n")
                                else:
                                    f.write(lines[j])
                                j += 1
                                if lines[j-1].strip() == "":
                                    break
                    except (ValueError, IndexError):
                        continue
    
    logging.info(f"Filtered tables saved to '{target_dir}' directory")
    logging.info(f"Total tables kept: {copied_count}")
    
    return copied_count

if __name__ == "__main__":
    print("\n" + "="*50)
    print("FILTERING TYPE 4 TABLES")
    print("="*50)
    print("Keeping only tables 1-16...")
    
    count = filter_type4_tables()
    
    print("\n" + "="*50)
    print("FILTERING COMPLETE")
    print("="*50)
    print(f"Tables kept: {count}")
    print(f"Output directory: type4_tables_filtered")
    print(f"CSV files: 1_Type4_Table_1.csv through {count}_Type4_Table_{count}.csv")
