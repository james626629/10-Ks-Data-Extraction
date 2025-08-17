"""
Test script for 10-K Table Extractor
Creates sample HTML files and tests extraction
"""

import os
from pathlib import Path
from extractor import Table10KExtractor


def create_sample_html():
    """Create a sample HTML file similar to 10-K format"""
    
    sample_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sample 10-K Filing</title>
    </head>
    <body>
        <div style="text-align:center">
            <h2>ARES CAPITAL CORPORATION AND SUBSIDIARIES</h2>
            <h3>CONSOLIDATED SCHEDULE OF INVESTMENTS</h3>
            <p>As of December 31, 2024</p>
            <p>(dollar amounts in millions)</p>
        </div>
        
        <table border="1" style="width:100%">
            <thead>
                <tr>
                    <th>Company</th>
                    <th>Business Description</th>
                    <th>Investment</th>
                    <th>Coupon</th>
                    <th>Reference</th>
                    <th>Spread</th>
                    <th>Acquisition Date</th>
                    <th>Maturity Date</th>
                    <th>Shares/Units</th>
                    <th>Principal</th>
                    <th>Amortized Cost</th>
                    <th>Fair Value</th>
                    <th>% of Net Assets</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>ABC Corporation</td>
                    <td>Healthcare services and software</td>
                    <td>First lien senior secured loan</td>
                    <td>9.38%</td>
                    <td>SOFR(Q)</td>
                    <td>3.88%</td>
                    <td>01/2024</td>
                    <td>01/2030</td>
                    <td>-</td>
                    <td>85.3</td>
                    <td>82.9</td>
                    <td>85.3</td>
                    <td>1.2%</td>
                </tr>
                <tr>
                    <td>XYZ Holdings</td>
                    <td>Manufacturing and distribution</td>
                    <td>First lien senior secured loan</td>
                    <td>10.50%</td>
                    <td>SOFR(Q)</td>
                    <td>5.00%</td>
                    <td>03/2024</td>
                    <td>03/2031</td>
                    <td>-</td>
                    <td>125.7</td>
                    <td>122.3</td>
                    <td>126.1</td>
                    <td>1.8%</td>
                </tr>
                <tr>
                    <td>Sample Corp</td>
                    <td>Business services</td>
                    <td>First lien senior secured loan</td>
                    <td>8.75%</td>
                    <td>SOFR(M)</td>
                    <td>3.25%</td>
                    <td>06/2024</td>
                    <td>06/2029</td>
                    <td>-</td>
                    <td>67.4</td>
                    <td>65.8</td>
                    <td>67.4</td>
                    <td>0.9%</td>
                </tr>
            </tbody>
        </table>
        
        <div style="margin-top:50px">
            <h3>FAIR VALUE MEASUREMENTS</h3>
            <p>As of December 31, 2024</p>
        </div>
        
        <table border="1" style="width:100%">
            <thead>
                <tr>
                    <th>Asset Category</th>
                    <th>Level 1</th>
                    <th>Level 2</th>
                    <th>Level 3</th>
                    <th>Total</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>First lien senior secured loans</td>
                    <td>-</td>
                    <td>1,250.5</td>
                    <td>8,750.3</td>
                    <td>10,000.8</td>
                </tr>
                <tr>
                    <td>Second lien senior secured loans</td>
                    <td>-</td>
                    <td>325.2</td>
                    <td>1,450.7</td>
                    <td>1,775.9</td>
                </tr>
                <tr>
                    <td>Preferred equity</td>
                    <td>15.3</td>
                    <td>-</td>
                    <td>523.4</td>
                    <td>538.7</td>
                </tr>
                <tr>
                    <td>Common equity</td>
                    <td>125.8</td>
                    <td>-</td>
                    <td>892.1</td>
                    <td>1,017.9</td>
                </tr>
                <tr>
                    <td><b>Total</b></td>
                    <td><b>141.1</b></td>
                    <td><b>1,575.7</b></td>
                    <td><b>11,616.5</b></td>
                    <td><b>13,333.3</b></td>
                </tr>
            </tbody>
        </table>
        
        <div style="margin-top:50px">
            <p>Some other text content that should not be extracted...</p>
        </div>
    </body>
    </html>
    """
    
    # Create test_files directory
    test_dir = Path('test_files')
    test_dir.mkdir(exist_ok=True)
    
    # Save sample HTML
    sample_file = test_dir / 'sample_10k.html'
    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write(sample_html)
    
    print(f"Created sample HTML file: {sample_file}")
    return str(sample_file)


def test_extraction():
    """Test the extraction functionality"""
    print("\n" + "="*60)
    print("TESTING 10-K TABLE EXTRACTOR")
    print("="*60)
    
    # Create sample file
    sample_file = create_sample_html()
    
    # Create extractor
    print("\nInitializing extractor...")
    extractor = Table10KExtractor(output_format='both')
    
    # Process the sample file
    print(f"\nProcessing sample file: {sample_file}")
    outputs = extractor.extract_and_save([sample_file], 'test_output')
    
    # Display results
    print("\n" + "="*60)
    print("EXTRACTION RESULTS")
    print("="*60)
    
    if 'csv' in outputs:
        print(f"\nCSV files created:")
        for csv_file in outputs['csv']:
            print(f"  - {csv_file}")
    
    if 'json' in outputs:
        print(f"\nJSON file created: {outputs['json']}")
    
    # Read and display summary
    summary_file = Path('test_output/csv/extraction_summary.csv')
    if summary_file.exists():
        print(f"\nSummary file: {summary_file}")
        import pandas as pd
        summary_df = pd.read_csv(summary_file)
        print("\nExtraction Summary:")
        print(summary_df.to_string())
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print("\nCheck the 'test_output' directory for extracted files.")
    print("The sample HTML file is in 'test_files/sample_10k.html'")


if __name__ == "__main__":
    test_extraction()
