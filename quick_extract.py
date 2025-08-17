"""
Quick Extract Utility
Simple script for quick extraction with minimal setup
"""

import sys
import os
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extractor import Table10KExtractor


def quick_extract(input_path: str, output_format: str = 'both'):
    """
    Quick extraction from a file or directory
    
    Args:
        input_path: File or directory path
        output_format: 'csv', 'json', or 'both'
    """
    path = Path(input_path)
    
    if not path.exists():
        print(f"Error: Path does not exist: {input_path}")
        return
    
    # Collect files to process
    files_to_process = []
    
    if path.is_file():
        # Single file
        if path.suffix.lower() in ['.htm', '.html']:
            files_to_process.append(str(path))
        else:
            print(f"Error: File must be .htm or .html: {path}")
            return
    else:
        # Directory
        for ext in ['*.htm', '*.html']:
            files_to_process.extend([str(f) for f in path.glob(ext)])
    
    if not files_to_process:
        print("No HTML files found to process")
        return
    
    print(f"\nProcessing {len(files_to_process)} file(s)...")
    
    # Create extractor and process
    extractor = Table10KExtractor(output_format=output_format)
    outputs = extractor.extract_and_save(files_to_process, 'extracted_output')
    
    # Report results
    print("\n" + "="*50)
    print("EXTRACTION COMPLETE")
    print("="*50)
    print(f"Files processed: {len(files_to_process)}")
    print(f"Output directory: extracted_output")
    
    if 'csv' in outputs and outputs['csv']:
        print(f"CSV files created: {len(outputs['csv'])}")
    if 'json' in outputs:
        print(f"JSON file: {outputs['json']}")
    
    print("\n✓ Success! Check the 'extracted_output' directory for results.")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("\n" + "="*50)
        print("10-K TABLE QUICK EXTRACTOR")
        print("="*50)
        print("\nUsage:")
        print("  python quick_extract.py <file_or_directory> [format]")
        print("\nExamples:")
        print("  python quick_extract.py myfile.html")
        print("  python quick_extract.py myfile.html csv")
        print("  python quick_extract.py html_files_directory json")
        print("  python quick_extract.py . both")
        print("\nFormat options: csv, json, both (default: both)")
        print("\nOutput will be saved to 'extracted_output' directory")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_format = sys.argv[2] if len(sys.argv) > 2 else 'both'
    
    if output_format not in ['csv', 'json', 'both']:
        print(f"Error: Invalid format '{output_format}'. Use 'csv', 'json', or 'both'")
        sys.exit(1)
    
    quick_extract(input_path, output_format)


if __name__ == "__main__":
    main()
