from bs4 import BeautifulSoup

# Read the HTML file
with open(r'C:\Users\james.goh.2022\Downloads\OBDC\obdc-20241231.htm', 'r', encoding='utf-8') as f:
    html = f.read()

soup = BeautifulSoup(html, 'html.parser')

# Find the Type 7 table
divs = soup.find_all('div', style=lambda v: v and 'padding-right:-9pt' in v and 'text-align:center' in v and 'text-indent:18pt' in v)

if divs:
    table = divs[0].find('table', style=lambda v: v and 'width:96.111%' in v)
    if table:
        rows = table.find_all('tr')
        print(f"Table has {len(rows)} rows")
        
        # Examine first 3 rows
        for i, row in enumerate(rows[:3]):
            cells = row.find_all(['td', 'th'])
            print(f"\nRow {i+1} has {len(cells)} cells:")
            for j, cell in enumerate(cells[:15]):
                text = cell.get_text(strip=True)
                print(f"  Cell {j}: '{text}'")
