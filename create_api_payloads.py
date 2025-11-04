import re
import json
import os

def extract_head_css(html_content):
    """Extract CSS from head section: style tags and link stylesheet tags"""
    css_parts = []
    
    # Find head section
    head_match = re.search(r'<head[^>]*>(.*?)</head>', html_content, re.IGNORECASE | re.DOTALL)
    if not head_match:
        return ""
    
    head_content = head_match.group(1)
    
    # Extract all <style> tags from head
    style_pattern = r'<style[^>]*>(.*?)</style>'
    for match in re.finditer(style_pattern, head_content, re.IGNORECASE | re.DOTALL):
        style_content = match.group(0)  # Include the full <style> tag
        css_parts.append(style_content)
    
    # Extract all <link rel="stylesheet"> tags from head
    link_pattern = r'<link[^>]*rel\s*=\s*["\']stylesheet["\'][^>]*>'
    for match in re.finditer(link_pattern, head_content, re.IGNORECASE):
        link_tag = match.group(0)
        css_parts.append(link_tag)
    
    return "\n".join(css_parts)

def extract_body_content(html_file_path):
    """Extract the body content from HTML file (everything inside <body> tags)"""
    print(f"Reading {html_file_path}...")
    
    with open(html_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract CSS from head
    head_css = extract_head_css(content)
    print(f"Extracted {len(head_css)} characters of CSS from head")
    
    # Find body tag (case insensitive)
    body_start_match = re.search(r'<body[^>]*>', content, re.IGNORECASE)
    body_end_match = re.search(r'</body>', content, re.IGNORECASE)
    
    if body_start_match and body_end_match:
        start_pos = body_start_match.end()
        end_pos = body_end_match.start()
        body_content = content[start_pos:end_pos]
        print(f"Extracted body content: {len(body_content)} characters")
        return body_content.strip(), head_css
    else:
        print("Warning: Could not find body tags, returning entire content")
        return content, head_css

def create_json_payload(file_path, bot_id, page_title, page_slug, menu_order=0, is_homepage=False):
    """Create JSON payload for API"""
    body_content, head_css = extract_body_content(file_path)
    
    # Wrap CSS and body content in a div tag
    # CSS first (in style tags or link tags), then body content
    if head_css:
        page_content = f"<div>\n{head_css}\n{body_content}\n</div>"
    else:
        page_content = f"<div>\n{body_content}\n</div>"
    
    payload = {
        "bot_id": bot_id,
        "page_title": page_title,
        "page_slug": page_slug,
        "page_content": page_content,
        "menu_order": menu_order,
        "is_homepage": is_homepage
    }
    
    return payload

if __name__ == '__main__':
    # You'll need to replace this with your actual bot_id
    BOT_ID = "YOUR_BOT_ID_HERE"  # Replace with actual bot_id from your system
    
    # Create payloads
    index_payload = create_json_payload(
        "www.houseoffestivals.in/index_imgbb.html",
        bot_id=BOT_ID,
        page_title="House of Festivals - Home",
        page_slug="home",
        menu_order=1,
        is_homepage=True
    )
    
    product_payload = create_json_payload(
        "www.houseoffestivals.in/product-page/baby-blue-cotton-suit-set-with-white-flower-design-chiffon-dupatta.html",
        bot_id=BOT_ID,
        page_title="Baby Blue Cotton Suit Set with White Flower Design Chiffon Dupatta",
        page_slug="baby-blue-cotton-suit-set-with-white-flower-design-chiffon-dupatta",
        menu_order=2,
        is_homepage=False
    )
    
    # Save to JSON files
    with open("index_page_payload.json", "w", encoding="utf-8") as f:
        json.dump(index_payload, f, indent=2, ensure_ascii=False)
    
    with open("product_page_payload.json", "w", encoding="utf-8") as f:
        json.dump(product_payload, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*60)
    print("JSON Payloads Created!")
    print("="*60)
    print("\n1. Index Page Payload: index_page_payload.json")
    print(f"   - Size: {os.path.getsize('index_page_payload.json') / 1024 / 1024:.2f} MB")
    print(f"   - Page Title: {index_payload['page_title']}")
    print(f"   - Is Homepage: {index_payload['is_homepage']}")
    
    print("\n2. Product Page Payload: product_page_payload.json")
    print(f"   - Size: {os.path.getsize('product_page_payload.json') / 1024 / 1024:.2f} MB")
    print(f"   - Page Title: {product_payload['page_title']}")
    print(f"   - Is Homepage: {product_payload['is_homepage']}")
    
    print("\n" + "="*60)
    print("POSTMAN INSTRUCTIONS:")
    print("="*60)
    print("1. Set method to POST")
    print("2. URL: https://api.fridayi.com/api/v2/popupbot/admin/webpages")
    print("3. Headers:")
    print("   - Authorization: Bearer YOUR_TOKEN_HERE")
    print("   - Content-Type: application/json")
    print("4. Body: Select 'raw' and 'JSON', then paste the content from the JSON files")
    print("\nWARNING: Don't forget to replace 'YOUR_BOT_ID_HERE' in the JSON files with your actual bot_id!")
