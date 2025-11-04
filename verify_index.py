import re

# Verify the recreated index.html
with open('www.houseoffestivals.in/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

imgbb_urls = re.findall(r'https?://i\.ibb\.co/[^\s"\'<>\`\)]+', content)
wix_image_urls = re.findall(r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`\)]+\.(jpg|jpeg|png|gif|webp|svg)', content, re.IGNORECASE)

print("=" * 60)
print("INDEX.HTML VERIFICATION")
print("=" * 60)
print(f"\nimgbb URLs found: {len(set(imgbb_urls))} unique, {len(imgbb_urls)} total")
print(f"Wix image URLs remaining: {len(set(wix_image_urls))} unique, {len(wix_image_urls)} total")

if imgbb_urls:
    print("\nSample imgbb URLs:")
    for url in list(set(imgbb_urls))[:5]:
        print(f"  {url}")

if wix_image_urls:
    print("\nWARNING: Sample remaining Wix image URLs:")
    for url in list(set(wix_image_urls))[:5]:
        print(f"  {url[:80]}")

# Check if HTML structure is valid
has_doctype = bool(re.search(r'<!DOCTYPE\s+html', content, re.I))
has_html_tag = bool(re.search(r'<html', content, re.I))
has_head = bool(re.search(r'<head', content, re.I))
has_body = bool(re.search(r'<body', content, re.I))

print("\n" + "=" * 60)
print("HTML STRUCTURE CHECK")
print("=" * 60)
print(f"DOCTYPE: {'YES' if has_doctype else 'NO'}")
print(f"HTML tag: {'YES' if has_html_tag else 'NO'}")
print(f"Head section: {'YES' if has_head else 'NO'}")
print(f"Body section: {'YES' if has_body else 'NO'}")

print("\n" + "=" * 60)
if len(set(imgbb_urls)) > 0 and len(set(wix_image_urls)) == 0:
    print("[SUCCESS] index.html is properly created with imgbb URLs!")
else:
    print("[STATUS] Verification complete.")
print("=" * 60)
