import re

with open(r'Recursos/08_Sitio_Web_Oficial/catalogo_assets.html', encoding='utf-8') as f:
    text = f.read()

# Let's inspect javascript or html data in catalogo_assets.html
slides_data = re.findall(r'\{[^{}]*id:\s*[\'"][^\'"]+[\'"][^{}]*\}', text)
print(f'Total slide objects found in JS: {len(slides_data)}')
for s in slides_data[:35]:
    print(s)

# Also let's inspect the cards
cards = re.findall(r'<div class="asset-card".*?</div>\s*</div>', text, re.DOTALL)
print(f'Total asset cards found: {len(cards)}')
for c in cards:
    title = re.search(r'<h3.*?>(.*?)</h3>', c)
    src = re.search(r'src=["\'](.*?)["\']', c)
    cat = re.search(r'<span class="category-pill.*?>(.*?)</span>', c)
    t_str = title.group(1) if title else 'No title'
    s_str = src.group(1) if src else 'No src'
    c_str = cat.group(1) if cat else 'No cat'
    print(f'{c_str:15} | {t_str:35} | {s_str}')
