import re

# Verify the navigation bar removal
with open('www.houseoffestivals.in/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Check for SITE_HEADER
header_tags = re.findall(r'<header[^>]*id=["\']SITE_HEADER["\'][^>]*>', content, re.IGNORECASE)
header_class = re.findall(r'<header[^>]*class="[^"]*SITE_HEADER[^"]*"[^>]*>', content, re.IGNORECASE)

print("=" * 60)
print("NAVIGATION BAR REMOVAL VERIFICATION")
print("=" * 60)
print(f"\nHeader tags with id='SITE_HEADER': {len(header_tags)}")
print(f"Header tags with class containing 'SITE_HEADER': {len(header_class)}")

if len(header_tags) == 0 and len(header_class) == 0:
    print("\n[SUCCESS] Navigation bar has been successfully removed!")
else:
    print("\n[WARNING] Some header elements may still be present")
    if header_tags:
        print("\nFound header tags with SITE_HEADER id:")
        for tag in header_tags[:3]:
            print(f"  {tag[:100]}")

print("=" * 60)
