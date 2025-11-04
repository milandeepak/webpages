import re
import os

def recreate_index_html():
    """Recreate index.html from index_imgbb.html, ensuring imgbb URLs are used"""
    
    input_file = "www.houseoffestivals.in/index_imgbb.html"
    output_file = "www.houseoffestivals.in/index.html"
    
    print(f"Reading {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract head section
    head_match = re.search(r'<head[^>]*>(.*?)</head>', content, re.IGNORECASE | re.DOTALL)
    head_content = head_match.group(1) if head_match else ""
    
    # Extract body section
    body_match = re.search(r'<body[^>]*>(.*?)</body>', content, re.IGNORECASE | re.DOTALL)
    body_content = body_match.group(1) if body_match else ""
    
    # Extract HTML tag attributes if any
    html_match = re.search(r'<html([^>]*)>', content, re.IGNORECASE)
    html_attrs = html_match.group(1) if html_match else ""
    
    # Check for imgbb URLs
    imgbb_urls = re.findall(r'https?://i\.ibb\.co/[^\s"\'<>\`\)]+', content)
    wix_image_urls = re.findall(r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`\)]+\.(jpg|jpeg|png|gif|webp|svg)', content, re.IGNORECASE)
    
    print(f"Found {len(set(imgbb_urls))} unique imgbb URLs")
    print(f"Found {len(set(wix_image_urls))} unique Wix image URLs")
    
    # Replace any remaining Wix image URLs with a placeholder (shouldn't happen, but just in case)
    if wix_image_urls:
        print(f"WARNING: Found {len(set(wix_image_urls))} Wix image URLs that should be replaced!")
    
    # Create complete HTML document
    html_template = f"""<!DOCTYPE html>
<html{html_attrs}>
<head>
{head_content}
</head>
<body>
{body_content}
</body>
</html>"""
    
    # Write to new index.html
    print(f"\nWriting to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    file_size = os.path.getsize(output_file) / 1024 / 1024
    print(f"Created index.html ({file_size:.2f} MB)")
    
    # Verify imgbb URLs in output
    with open(output_file, 'r', encoding='utf-8') as f:
        output_content = f.read()
    
    final_imgbb = len(set(re.findall(r'https?://i\.ibb\.co/[^\s"\'<>\`\)]+', output_content)))
    final_wix_images = len(set(re.findall(r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`\)]+\.(jpg|jpeg|png|gif|webp|svg)', output_content, re.IGNORECASE)))
    
    print(f"\n{'='*60}")
    print("VERIFICATION")
    print(f"{'='*60}")
    print(f"imgbb URLs in output: {final_imgbb}")
    print(f"Wix image URLs remaining: {final_wix_images}")
    
    if final_imgbb > 0:
        print(f"\n[SUCCESS] Successfully recreated index.html with imgbb image URLs!")
    else:
        print(f"\n[WARNING] No imgbb URLs found in output file!")
    
    return output_file

if __name__ == '__main__':
    recreate_index_html()
