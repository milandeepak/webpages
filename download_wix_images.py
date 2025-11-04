import re
import os
import requests
from pathlib import Path
from urllib.parse import urlparse, unquote
import time

def extract_wix_image_urls(html_file_path):
    """Extract all Wix static image URLs from HTML file"""
    print(f"Reading {html_file_path}...")
    
    with open(html_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find all Wix static media URLs
    pattern = r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`\)]+'
    urls = set(re.findall(pattern, content))
    
    # Clean URLs (remove query parameters, fragments, etc.)
    clean_urls = set()
    for url in urls:
        # Split by ? and take first part
        clean_url = url.split('?')[0].split(')')[0]
        # Remove trailing characters that might be invalid
        clean_url = clean_url.rstrip('.,;:!?')
        if clean_url.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.avif')):
            clean_urls.add(clean_url)
    
    print(f"Found {len(clean_urls)} unique Wix image URLs")
    return sorted(clean_urls)

def get_filename_from_url(url):
    """Extract filename from URL"""
    parsed = urlparse(url)
    path = unquote(parsed.path)
    filename = os.path.basename(path)
    
    # If no filename in path, try to construct one
    if not filename or '.' not in filename:
        # Extract from the path structure
        parts = path.split('/')
        for part in reversed(parts):
            if part and '.' in part:
                filename = part
                break
    
    return filename or "image.jpg"

def download_image(url, save_folder, url_map=None, retries=3):
    """Download a single image from URL"""
    try:
        # Get filename
        filename = get_filename_from_url(url)
        
        # Handle duplicate filenames by using URL hash
        if url_map is not None:
            # Check if this URL was already processed
            for fname, furl in url_map.items():
                if furl == url:
                    # Same URL, skip
                    filepath = os.path.join(save_folder, fname)
                    if os.path.exists(filepath):
                        return True, fname, "already exists"
            
            # Check if filename is already taken by different URL
            original_filename = filename
            counter = 1
            while filename in url_map:
                name, ext = os.path.splitext(original_filename)
                filename = f"{name}_{counter}{ext}"
                counter += 1
            
            url_map[filename] = url
        
        # Create full path
        filepath = os.path.join(save_folder, filename)
        
        # Skip if already exists
        if os.path.exists(filepath):
            return True, filename, "already exists"
        
        # Download with retries
        for attempt in range(retries):
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                response = requests.get(url, headers=headers, timeout=30, stream=True)
                response.raise_for_status()
                
                # Save file and track size
                file_size = 0
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            file_size += len(chunk)
                
                return True, filename, f"downloaded ({file_size} bytes)"
            
            except requests.exceptions.RequestException as e:
                if attempt < retries - 1:
                    time.sleep(1)  # Wait before retry
                    continue
                else:
                    return False, filename, f"error: {str(e)}"
    
    except Exception as e:
        return False, get_filename_from_url(url), f"error: {str(e)}"

def main():
    # Create download folder
    download_folder = "downloaded_images"
    os.makedirs(download_folder, exist_ok=True)
    
    # HTML files to process
    html_files = [
        "www.houseoffestivals.in/index_imgbb.html",
        "www.houseoffestivals.in/product-page/baby-blue-cotton-suit-set-with-white-flower-design-chiffon-dupatta.html"
    ]
    
    all_urls = set()
    
    # Extract URLs from all HTML files
    for html_file in html_files:
        if os.path.exists(html_file):
            urls = extract_wix_image_urls(html_file)
            all_urls.update(urls)
    
    print(f"\nTotal unique image URLs to download: {len(all_urls)}")
    print(f"Download folder: {os.path.abspath(download_folder)}")
    print("\nStarting downloads...\n")
    
    # Download each image
    success_count = 0
    failed_count = 0
    skipped_count = 0
    url_map = {}  # Track filenames to handle duplicates
    
    for i, url in enumerate(all_urls, 1):
        print(f"[{i}/{len(all_urls)}] {os.path.basename(url)[:60]}...", end=" ")
        
        success, filename, status = download_image(url, download_folder, url_map)
        
        if success:
            if "already exists" in status:
                skipped_count += 1
                print(f"[OK] Skipped ({status})")
            else:
                success_count += 1
                print(f"[OK] {status}")
        else:
            failed_count += 1
            print(f"[FAIL] {status}")
        
        # Small delay to avoid overwhelming the server
        time.sleep(0.1)
    
    # Summary
    print("\n" + "=" * 60)
    print("DOWNLOAD SUMMARY")
    print("=" * 60)
    print(f"Total URLs: {len(all_urls)}")
    print(f"Successfully downloaded: {success_count}")
    print(f"Skipped (already exists): {skipped_count}")
    print(f"Failed: {failed_count}")
    print(f"\nImages saved to: {os.path.abspath(download_folder)}")

if __name__ == '__main__':
    main()
