import re

def remove_navigation_bar():
    """Remove navigation bar from index.html"""
    
    html_file = "www.houseoffestivals.in/index.html"
    
    print(f"Reading {html_file}...")
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_size = len(content)
    
    # Find the header tag with id="SITE_HEADER"
    header_match = re.search(r'<header[^>]*id=["\']SITE_HEADER["\'][^>]*>', content, re.IGNORECASE)
    
    if not header_match:
        # Try alternative pattern
        header_match = re.search(r'<header[^>]*class="[^"]*SITE_HEADER[^"]*"[^>]*>', content, re.IGNORECASE)
    
    if header_match:
        start_pos = header_match.start()
        print(f"Found SITE_HEADER starting at position {start_pos}")
        
        # Find the matching closing </header> tag by counting opening/closing tags
        pos = header_match.end()
        depth = 1
        
        # We need to count both <header> and <div> tags since header contains divs
        while pos < len(content) and depth > 0:
            # Find next <header or </header>
            next_header_open = content.find('<header', pos)
            next_header_close = content.find('</header>', pos)
            
            # Also check for div tags that might be part of the structure
            # But we'll primarily track header tags
            
            if next_header_close == -1:
                # No closing header tag found, try to find any closing tag
                break
            
            if next_header_open != -1 and next_header_open < next_header_close:
                # Found an opening header tag before closing
                depth += 1
                pos = next_header_open + 7
            else:
                # Found closing header tag
                depth -= 1
                if depth == 0:
                    # Found the matching closing tag
                    end_pos = next_header_close + 9  # length of '</header>'
                    removed_content = content[start_pos:end_pos]
                    content = content[:start_pos] + content[end_pos:]
                    print(f"Removed SITE_HEADER section ({len(removed_content)} characters)")
                    break
                pos = next_header_close + 9
        else:
            print("Warning: Could not find matching closing </header> tag")
            # Fall back to CSS hiding
            header_match = None
    
    if not header_match:
        # Use CSS to hide it instead
        print("Using CSS to hide navigation bar...")
        
        hide_css = '''<style id="hide-navbar">
#SITE_HEADER, 
header[id="SITE_HEADER"],
header.SITE_HEADER,
#SITE_HEADER_WRAPPER, 
[data-testid="SITE_HEADER"] { 
    display: none !important; 
    visibility: hidden !important; 
    height: 0 !important; 
    overflow: hidden !important; 
    margin: 0 !important; 
    padding: 0 !important; 
    position: absolute !important;
    left: -9999px !important;
}
</style>'''
        
        # Insert into head section
        head_end = content.find('</head>')
        if head_end != -1 and 'hide-navbar' not in content:
            content = content[:head_end] + hide_css + '\n' + content[head_end:]
            print("Added CSS to hide navigation bar")
    
    # Write back
    print(f"\nWriting updated file...")
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    new_size = len(content)
    print(f"Original size: {original_size / 1024 / 1024:.2f} MB")
    print(f"New size: {new_size / 1024 / 1024:.2f} MB")
    if original_size > new_size:
        print(f"Removed: {(original_size - new_size) / 1024:.2f} KB")
    
    print("\n[SUCCESS] Navigation bar has been removed/hidden from index.html")

if __name__ == '__main__':
    remove_navigation_bar()
