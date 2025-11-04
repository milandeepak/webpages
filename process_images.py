import re
import os
import base64
import requests
import json
from pathlib import Path
from urllib.parse import unquote

def extract_image_paths(html_content):
    """Extract all image paths from HTML content"""
    # Pattern for src="..." or src='...' attributes
    patterns = [
        r'src=["\']([^"\']+\.(?:jpg|jpeg|png|gif|webp|svg))["\']',
        r'href=["\']([^"\']+\.(?:jpg|jpeg|png|gif|webp|svg))["\']',
        r'background.*?url\(["\']?([^"\'()]+\.(?:jpg|jpeg|png|gif|webp|svg))["\']?\)',
        r'url\(["\']?([^"\'()]+\.(?:jpg|jpeg|png|gif|webp|svg))["\']?\)'
    ]
    
    image_paths = set()
    for pattern in patterns:
        matches = re.finditer(pattern, html_content, re.IGNORECASE)
        for match in matches:
            path = match.group(1)
            # Remove URL parameters and query strings
            path = path.split('?')[0]
            # Decode URL encoding
            path = unquote(path)
            # Remove ../ prefix if present
            if path.startswith('../'):
                path = path[3:]
            image_paths.add(path)
    
    return sorted(image_paths)

def find_local_image_file(image_path, base_dir):
    """Find the actual local file for an image path"""
    # Remove query parameters and fragments
    clean_path = image_path.split('?')[0].split('#')[0]
    
    # Try the full path as-is first
    possible_paths = [
        os.path.join(base_dir, clean_path),
        os.path.join(base_dir, '..', clean_path),
        os.path.join(base_dir, clean_path.lstrip('../')),
    ]
    
    # If path contains /media/, try to construct the full path
    if '/media/' in clean_path:
        # Extract the media directory structure
        media_part = clean_path.split('/media/')[-1]
        # Split by / to get parts
        parts = media_part.split('/')
        
        # The base directory name (like 449c49_02932f9e73b64920817c758133cd8944_mv2.jpg)
        base_media_dir = parts[0]
        
        # Try the exact path from static.wixstatic.com/media/
        full_exact_path = os.path.join(base_dir, 'static.wixstatic.com', 'media', media_part)
        possible_paths.insert(0, full_exact_path)
        
        # Also try with ../ prefix
        if not full_exact_path.startswith('../'):
            possible_paths.insert(0, os.path.join(base_dir, '..', 'static.wixstatic.com', 'media', media_part))
        
        # If the path ends with a filename, try finding that file in the directory structure
        if len(parts) > 1 and '.' in parts[-1]:
            # The last part is likely the filename
            filename = parts[-1]
            # Try to find it in the directory tree
            media_base_dir = os.path.join(base_dir, 'static.wixstatic.com', 'media', base_media_dir)
            # Recursively search for the file
            if os.path.exists(media_base_dir) and os.path.isdir(media_base_dir):
                for root, dirs, files in os.walk(media_base_dir):
                    if filename in files:
                        possible_paths.insert(0, os.path.join(root, filename))
        
        # Try finding any file with same base name in the directory
        if '_mv2.' in base_media_dir:
            media_base_dir = os.path.join(base_dir, 'static.wixstatic.com', 'media', base_media_dir)
            if os.path.exists(media_base_dir) and os.path.isdir(media_base_dir):
                # Look for files recursively
                for root, dirs, files in os.walk(media_base_dir):
                    # Look for files with same base name or any image file
                    for file in files:
                        if file.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                            # Prefer files with the same base name
                            if base_media_dir.split('_mv2.')[0] in file:
                                possible_paths.insert(0, os.path.join(root, file))
                                break
    
    # Check all possible paths
    for path in possible_paths:
        try:
            if os.path.exists(path) and os.path.isfile(path):
                return path
        except:
            pass
    
    return None

def upload_to_imgbb(image_path, api_key):
    """Upload image to imgbb and return the URL"""
    api_url = "https://api.imgbb.com/1/upload"
    
    try:
        with open(image_path, 'rb') as file:
            # Read file and encode to base64
            file_content = file.read()
            base64_image = base64.b64encode(file_content).decode('utf-8')
            
            # Prepare the request
            payload = {
                'key': api_key,
                'image': base64_image
            }
            
            # Upload to imgbb
            response = requests.post(api_url, data=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    return result['data']['url']
                else:
                    print(f"Error uploading {image_path}: {result.get('error', 'Unknown error')}")
                    print(f"Response: {result}")
            else:
                print(f"Error uploading {image_path}: HTTP {response.status_code}")
                print(f"Response: {response.text}")
                
    except Exception as e:
        print(f"Exception uploading {image_path}: {str(e)}")
    
    return None

def process_html_file(html_file_path, api_key):
    """Main function to process the HTML file"""
    # Get the workspace root (assuming we're running from the workspace root)
    html_abs_path = os.path.abspath(html_file_path)
    base_dir = os.path.dirname(html_abs_path)
    
    # If html is in www.houseoffestivals.in, base should be one level up
    if 'www.houseoffestivals.in' in html_abs_path:
        base_dir = os.path.dirname(base_dir)
    
    print(f"Reading HTML file: {html_file_path}")
    with open(html_file_path, 'r', encoding='utf-8', errors='ignore') as f:
        html_content = f.read()
    
    print("Extracting image paths...")
    image_paths = extract_image_paths(html_content)
    print(f"Found {len(image_paths)} unique image paths")
    
    # Create mapping of old paths to new URLs
    image_mapping = {}
    
    print("\nProcessing images...")
    for i, img_path in enumerate(image_paths, 1):
        print(f"\n[{i}/{len(image_paths)}] Processing: {img_path}")
        
        # Find local file
        local_file = find_local_image_file(img_path, base_dir)
        if not local_file:
            print(f"  Warning: Could not find local file for {img_path}")
            continue
        
        print(f"  Found local file: {local_file}")
        
        # Upload to imgbb
        print(f"  Uploading to imgbb...")
        imgbb_url = upload_to_imgbb(local_file, api_key)
        
        if imgbb_url:
            print(f"  Success! URL: {imgbb_url}")
            # Map all variations of the path
            image_mapping[img_path] = imgbb_url
            # Also map with ../ prefix
            if not img_path.startswith('../'):
                image_mapping[f'../{img_path}'] = imgbb_url
            # Map full URLs if present
            if img_path.startswith('http'):
                image_mapping[img_path] = imgbb_url
        else:
            print(f"  Failed to upload")
    
    # Replace image URLs in HTML
    print("\n\nReplacing image URLs in HTML...")
    for old_path, new_url in image_mapping.items():
        # Replace in src attributes
        html_content = re.sub(
            rf'(src=["\']){re.escape(old_path)}(["\'])',
            rf'\1{new_url}\2',
            html_content,
            flags=re.IGNORECASE
        )
        # Replace in href attributes
        html_content = re.sub(
            rf'(href=["\']){re.escape(old_path)}(["\'])',
            rf'\1{new_url}\2',
            html_content,
            flags=re.IGNORECASE
        )
        # Replace in url() CSS
        html_content = re.sub(
            rf'url\(["\']?{re.escape(old_path)}["\']?\)',
            f'url("{new_url}")',
            html_content,
            flags=re.IGNORECASE
        )
        # Replace in BACKGROUND attributes
        html_content = re.sub(
            rf'(BACKGROUND=["\']){re.escape(old_path)}(["\'])',
            rf'\1{new_url}\2',
            html_content,
            flags=re.IGNORECASE
        )
    
    # Save new HTML file with _imgbb suffix
    output_file = os.path.join(os.path.dirname(html_file_path), os.path.basename(html_file_path).replace('.html', '_imgbb.html'))
    print(f"\nSaving updated HTML to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"\nDone! Processed {len(image_mapping)} images.")
    print(f"Updated HTML saved to: {output_file}")
    
    return output_file

if __name__ == '__main__':
    import sys
    
    html_file = 'www.houseoffestivals.in/product-page/baby-blue-cotton-suit-set-with-white-stripes-chiffon-dupatta.html'
    
    # Use provided API key
    api_key = "0318660e2a07b0570ca3c07a34979946"
    
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
    
    print(f"Using imgbb API key: {api_key[:10]}...")
    print("\nStarting image processing...\n")
    
    process_html_file(html_file, api_key) 