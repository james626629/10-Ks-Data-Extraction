"""
Batch Processor for 10-K Table Extraction
Provides easy interface for processing multiple HTML files
"""

import os
import sys
import glob
from pathlib import Path
from extractor import Table10KExtractor
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def process_directory(input_dir: str, output_dir: str = 'output', 
                     pattern: str = '*.htm*', output_format: str = 'both'):
    """
    Process all HTML files in a directory
    
    Args:
        input_dir: Directory containing HTML files
        output_dir: Directory for output files
        pattern: File pattern to match (default: *.htm*)
        output_format: Output format ('csv', 'json', or 'both')
    """
    # Find all matching files
    input_path = Path(input_dir)
    if not input_path.exists():
        logger.error(f"Input directory does not exist: {input_dir}")
        return
    
    # Get all HTML files
    html_files = []
    for ext in ['*.htm', '*.html']:
        html_files.extend(list(input_path.glob(ext)))
    
    if not html_files:
        logger.warning(f"No HTML files found in {input_dir}")
        return
    
    logger.info(f"Found {len(html_files)} HTML files to process")
    
    # Create extractor
    extractor = Table10KExtractor(output_format=output_format)
    
    # Process files
    file_paths = [str(f) for f in html_files]
    outputs = extractor.extract_and_save(file_paths, output_dir)
    
    # Print summary
    print("\n" + "="*60)
    print("BATCH PROCESSING COMPLETE")
    print("="*60)
    print(f"Files processed: {len(html_files)}")
    print(f"Output directory: {output_dir}")
    
    if 'csv' in outputs:
        print(f"CSV files created: {len(outputs['csv'])}")
    if 'json' in outputs:
        print(f"Consolidated JSON: {outputs['json']}")
    
    return outputs


def interactive_mode():
    """Interactive mode for user input"""
    print("\n" + "="*60)
    print("10-K TABLE EXTRACTOR - BATCH PROCESSOR")
    print("="*60)
    
    # Get input directory
    while True:
        input_dir = input("Enter the directory containing HTML files (or 'quit' to exit): ").strip()
        if input_dir.lower() == 'quit':
            return
        if os.path.exists(input_dir):
            break
        print(f"Directory not found: {input_dir}")
    
    # Get output directory
    output_dir = input("Enter output directory (press Enter for 'output'): ").strip()
    if not output_dir:
        output_dir = 'output'
    
    # Get output format
    print("\nOutput format options:")
    print("1. CSV only")
    print("2. JSON only")
    print("3. Both CSV and JSON")
    
    format_choice = input("Select format (1-3, default is 3): ").strip()
    format_map = {'1': 'csv', '2': 'json', '3': 'both', '': 'both'}
    output_format = format_map.get(format_choice, 'both')
    
    print(f"\nProcessing files from: {input_dir}")
    print(f"Output will be saved to: {output_dir}")
    print(f"Format: {output_format}")
    
    confirm = input("\nProceed? (y/n): ").strip().lower()
    if confirm == 'y':
        process_directory(input_dir, output_dir, output_format=output_format)
    else:
        print("Operation cancelled")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Batch process 10-K HTML files')
    parser.add_argument('--input-dir', help='Directory containing HTML files')
    parser.add_argument('--output-dir', default='output', help='Output directory')
    parser.add_argument('--format', choices=['csv', 'json', 'both'], default='both',
                       help='Output format')
    parser.add_argument('--interactive', action='store_true', 
                       help='Run in interactive mode')
    
    args = parser.parse_args()
    
    if args.interactive or not args.input_dir:
        interactive_mode()
    else:
        process_directory(args.input_dir, args.output_dir, output_format=args.format)


if __name__ == "__main__":
    main()
