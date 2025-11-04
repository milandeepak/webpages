import re

# Check index_imgbb.html
with open('www.houseoffestivals.in/index_imgbb.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find imgbb URLs
imgbb_pattern = r'https?://i\.ibb\.co/[^\s"\'<>\`]+'
imgbb_urls = set(re.findall(imgbb_pattern, content))

# Find Wix static URLs
wix_pattern = r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`]+'
wix_urls = set(re.findall(wix_pattern, content))

print("=" * 60)
print("IMAGE STORAGE LOCATION CHECK")
print("=" * 60)
print(f"\nIndex Page (index_imgbb.html):")
print(f"  - imgbb URLs: {len(imgbb_urls)}")
print(f"  - Wix static URLs: {len(wix_urls)}")

if imgbb_urls:
    print("\n  Sample imgbb URLs:")
    for url in list(imgbb_urls)[:3]:
        print(f"    {url[:80]}...")

if wix_urls:
    print("\n  Sample Wix URLs:")
    for url in list(wix_urls)[:3]:
        print(f"    {url[:80]}...")

print("\n" + "=" * 60)
print("LOCAL STORAGE:")
print("=" * 60)
print("  Local copies of original images are in: static.wixstatic.com/media/")
print("  (These are the original files before upload to imgbb)")
print("\n  External storage (imgbb): https://i.ibb.co/")
print("  (Images were uploaded here and URLs replaced in HTML)")
