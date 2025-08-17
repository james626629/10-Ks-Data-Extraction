import json

# Load the extracted data
with open('type7_tables_output/type7_tables.json', 'r') as f:
    data = json.load(f)

table_data = data[0]['data']

# Analyze each column
num_cols = len(table_data[0]) if table_data else 0
print(f"Table has {len(table_data)} rows and {num_cols} columns\n")

for col_idx in range(num_cols):
    non_empty_count = 0
    sample_values = []
    
    for row_idx, row in enumerate(table_data):
        if col_idx < len(row) and row[col_idx]:
            non_empty_count += 1
            if len(sample_values) < 3:
                sample_values.append(f"Row {row_idx+1}: '{row[col_idx]}'")
    
    print(f"Column {col_idx}: {non_empty_count} non-empty cells")
    if sample_values:
        for val in sample_values:
            print(f"  {val}")
    print()
