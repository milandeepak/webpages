import os
import base64
import requests
import json
from pathlib import Path
import re
import time

# imgbb API key
IMGBB_API_KEY = "0318660e2a07b0570ca3c07a34979946"
IMGBB_UPLOAD_URL = "https://api.imgbb.com/1/upload"

def upload_image_to_imgbb(image_path, api_key):
    """Upload a single image to imgbb and return the URL"""
    try:
        # Read and encode image
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Prepare payload
        payload = {
            'key': api_key,
            'image': image_data
        }
        
        # Upload
        response = requests.post(IMGBB_UPLOAD_URL, data=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        if result.get('success'):
            imgbb_url = result['data']['url']
            return True, imgbb_url
        else:
            return False, f"API error: {result.get('error', {}).get('message', 'Unknown error')}"
    
    except Exception as e:
        return False, f"Upload error: {str(e)}"

def extract_base_name(filename):
    """Extract base name from filename (remove _1, _2 suffixes and extension)"""
    # Remove numbered suffixes like _1, _2
    base = re.sub(r'_\d+$', '', filename)
    # Remove extension
    base = os.path.splitext(base)[0]
    return base

def find_wix_url_for_image(image_filename, html_content):
    """Find the Wix URL that corresponds to this image filename"""
    # Get base name without extension and numbered suffix
    base_name = extract_base_name(image_filename)
    
    # Extract the unique identifier part (usually the hash-like string)
    # Format is typically: 449c49_02932f9e73b64920817c758133cd8944~mv2
    parts = base_name.split('_')
    if len(parts) >= 2:
        # Try to find URLs containing the identifier parts
        identifier = parts[0]  # e.g., "449c49"
        if len(parts) > 1 and parts[1]:
            hash_part = parts[1].split('~')[0]  # e.g., "02932f9e73b64920817c758133cd8944"
        else:
            hash_part = None
    else:
        # Try to use the whole base name
        identifier = base_name
        hash_part = None
    
    # Find all Wix URLs in HTML
    wix_url_pattern = r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`\)]+'
    all_wix_urls = set(re.findall(wix_url_pattern, html_content))
    
    # Clean URLs
    clean_urls = {}
    for url in all_wix_urls:
        clean_url = url.split('?')[0].split(')')[0]
        clean_url = clean_url.rstrip('.,;:!?')
        clean_urls[clean_url] = url  # Keep original for replacement
    
    # Match URLs
    matched_urls = []
    for clean_url in clean_urls.keys():
        url_lower = clean_url.lower()
        
        # Check if URL contains identifier and/or hash part
        if identifier and identifier.lower() in url_lower:
            if hash_part and hash_part.lower() in url_lower:
                # Both parts match - strong match
                matched_urls.append(clean_urls[clean_url])
            elif not hash_part or len(hash_part) < 8:
                # Only identifier matches, but that's okay
                matched_urls.append(clean_urls[clean_url])
        elif base_name.lower() in url_lower:
            # Base name matches
            matched_urls.append(clean_urls[clean_url])
    
    return list(set(matched_urls))

def main():
    # Paths
    downloaded_folder = "downloaded_images"
    html_file = "www.houseoffestivals.in/index_imgbb.html"
    output_file = "www.houseoffestivals.in/index_imgbb.html"
    
    # Check if folder exists
    if not os.path.exists(downloaded_folder):
        print(f"Error: Folder '{downloaded_folder}' not found!")
        return
    
    # Read HTML file
    print(f"Reading HTML file: {html_file}")
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Get all image files
    image_files = []
    for file in os.listdir(downloaded_folder):
        file_path = os.path.join(downloaded_folder, file)
        if os.path.isfile(file_path) and file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg')):
            image_files.append(file)
    
    print(f"\nFound {len(image_files)} images to upload")
    print("Starting uploads...\n")
    
    # Upload images and create URL mapping
    url_mapping = {}  # Maps Wix URLs to imgbb URLs
    uploaded_hashes = {}  # Track uploaded images by content hash to avoid duplicates
    upload_count = 0
    skip_count = 0
    error_count = 0
    duplicate_count = 0
    
    import hashlib
    
    for i, image_file in enumerate(image_files, 1):
        image_path = os.path.join(downloaded_folder, image_file)
        
        # Calculate file hash to detect duplicates
        with open(image_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        
        # Check if we've already uploaded this image (duplicate detection)
        if file_hash in uploaded_hashes:
            imgbb_url = uploaded_hashes[file_hash]
            duplicate_count += 1
            print(f"[{i}/{len(image_files)}] {image_file[:50]}...", end=" ")
            print(f"[DUP] Using existing imgbb URL")
        else:
            print(f"[{i}/{len(image_files)}] Uploading {image_file[:50]}...", end=" ")
            
            # Upload to imgbb
            success, result = upload_image_to_imgbb(image_path, IMGBB_API_KEY)
            
            if success:
                imgbb_url = result
                uploaded_hashes[file_hash] = imgbb_url  # Store for future duplicates
                upload_count += 1
            else:
                error_count += 1
                print(f"[FAIL] {result}")
                continue
        
        # Find corresponding Wix URLs in HTML
        wix_urls = find_wix_url_for_image(image_file, html_content)
        
        if wix_urls:
            # Map all found Wix URLs to this imgbb URL
            for wix_url in wix_urls:
                url_mapping[wix_url] = imgbb_url
            print(f"[OK] {len(wix_urls)} URL(s) mapped")
        else:
            # No matching Wix URL found
            skip_count += 1
            print(f"[SKIP] No matching Wix URL found")
        
        # Small delay to avoid rate limiting
        time.sleep(0.5)
    
    print(f"\n{'='*60}")
    print("UPLOAD SUMMARY")
    print(f"{'='*60}")
    print(f"Total images: {len(image_files)}")
    print(f"Successfully uploaded: {upload_count}")
    print(f"Duplicates (skipped upload): {duplicate_count}")
    print(f"Skipped (no matching URL): {skip_count}")
    print(f"Errors: {error_count}")
    print(f"Total URL mappings: {len(url_mapping)}")
    
    # Replace URLs in HTML
    if url_mapping:
        print(f"\n{'='*60}")
        print("REPLACING URLs IN HTML...")
        print(f"{'='*60}")
        
        replacement_count = 0
        for wix_url, imgbb_url in url_mapping.items():
            # Escape special regex characters in the Wix URL
            escaped_wix_url = re.escape(wix_url)
            
            # Create pattern that matches the URL with optional query parameters
            # The Wix URL might have query params in the HTML, so we need to match those too
            pattern = escaped_wix_url + r'(?:\?[^\s"\'<>\`\)]*)?'
            
            # Count matches before replacement
            matches = len(re.findall(pattern, html_content))
            
            if matches > 0:
                # Replace with imgbb URL (without query params, as imgbb URLs don't need them)
                html_content = re.sub(
                    pattern,
                    imgbb_url,
                    html_content
                )
                replacement_count += matches
        
        print(f"Replaced {replacement_count} URL occurrences")
        
        # Save updated HTML
        print(f"\nSaving updated HTML to: {output_file}")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print("Done! HTML file has been updated with imgbb URLs.")
    else:
        print("\nNo URLs to replace. HTML file was not modified.")

if __name__ == '__main__':
    main()
