import re
import os
from pathlib import Path

def optimize_html(html_file_path):
    """Optimize HTML file for faster loading"""
    
    print(f"Reading {html_file_path}...")
    with open(html_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_size = len(content)
    print(f"Original size: {original_size / 1024 / 1024:.2f} MB")
    
    # 1. Add defer to non-critical scripts (but not inline scripts)
    # Scripts that already have async/defer are skipped
    def add_defer_to_script(match):
        script_tag = match.group(0)
        # Skip if already has defer, async, or is inline
        if 'defer' in script_tag.lower() or 'async' in script_tag.lower():
            return script_tag
        if 'data-url=' in script_tag:  # Inline script with data-url
            return script_tag
        if match.group(1) and match.group(1).strip():  # Has src attribute
            # Add defer before closing tag
            if script_tag.endswith('>'):
                return script_tag[:-1] + ' defer>'
        return script_tag
    
    # Pattern for script tags with src
    content = re.sub(r'<script([^>]*src=["\']([^"\']+)["\'][^>]*)>', add_defer_to_script, content, flags=re.IGNORECASE)
    
    # 2. Add loading="lazy" to images that don't have it and aren't marked as high priority
    def add_lazy_loading(match):
        img_tag = match.group(0)
        # Skip if already has loading attribute or fetchpriority="high"
        if 'loading=' in img_tag.lower() or 'fetchpriority="high"' in img_tag.lower():
            return img_tag
        # Add loading="lazy" before closing tag
        if img_tag.endswith('>'):
            return img_tag[:-1] + ' loading="lazy">'
        elif img_tag.endswith('/>'):
            return img_tag[:-2] + ' loading="lazy" />'
        return img_tag
    
    content = re.sub(r'<img([^>]+)>', add_lazy_loading, content, flags=re.IGNORECASE)
    
    # 3. Add preconnect and dns-prefetch for external domains
    head_end = content.find('</head>')
    if head_end > 0:
        preconnect_tags = '''
    <!-- Performance optimization: Preconnect to external domains -->
    <link rel="preconnect" href="https://static.parastorage.com" crossorigin>
    <link rel="dns-prefetch" href="https://static.parastorage.com">
    <link rel="preconnect" href="https://static.wixstatic.com" crossorigin>
    <link rel="dns-prefetch" href="https://static.wixstatic.com">
    <link rel="preconnect" href="https://i.ibb.co" crossorigin>
    <link rel="dns-prefetch" href="https://i.ibb.co">
    <link rel="dns-prefetch" href="https://browser.sentry-cdn.com">
'''
        
        # Check if preconnect tags already exist
        if 'preconnect' not in content[:head_end]:
            content = content[:head_end] + preconnect_tags + content[head_end:]
    
    # 4. Add resource hints for critical CSS and fonts
    # This is already done by Wix in most cases, but we can ensure it
    
    # 5. Remove empty lines (minor optimization)
    # content = re.sub(r'\n\s*\n', '\n', content)  # Skip this as it might break formatting
    
    new_size = len(content)
    print(f"Optimized size: {new_size / 1024 / 1024:.2f} MB")
    print(f"Size change: {(new_size - original_size) / 1024:.2f} KB")
    
    # Save optimized file
    output_file = html_file_path.replace('.html', '_optimized.html')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\nOptimized file saved to: {output_file}")
    return output_file

if __name__ == '__main__':
    import sys
    
    files_to_optimize = [
        'www.houseoffestivals.in/index_imgbb.html',
        'www.houseoffestivals.in/product-page/baby-blue-cotton-suit-set-with-white-flower-design-chiffon-dupatta.html'
    ]
    
    if len(sys.argv) > 1:
        files_to_optimize = sys.argv[1:]
    
    for file_path in files_to_optimize:
        if os.path.exists(file_path):
            print(f"\n{'='*60}")
            print(f"Optimizing: {file_path}")
            print(f"{'='*60}\n")
            optimize_html(file_path)
        else:
            print(f"File not found: {file_path}")
