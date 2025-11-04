import re

with open('www.houseoffestivals.in/index_imgbb.html', 'r', encoding='utf-8') as f:
    content = f.read()

imgbb_urls = re.findall(r'https?://i\.ibb\.co/[^\s"\'<>\`\)]+', content)
wix_urls = re.findall(r'https?://static\.wixstatic\.com/media/[^\s"\'<>\`\)]+', content)

print("=" * 60)
print("URL REPLACEMENT VERIFICATION")
print("=" * 60)
print(f"\nimgbb URLs found: {len(set(imgbb_urls))} unique, {len(imgbb_urls)} total")
print(f"Wix URLs remaining: {len(set(wix_urls))} unique, {len(wix_urls)} total")

if imgbb_urls:
    print("\nSample imgbb URLs:")
    for url in list(set(imgbb_urls))[:5]:
        print(f"  {url}")

if wix_urls:
    print("\nSample remaining Wix URLs:")
    for url in list(set(wix_urls))[:5]:
        print(f"  {url[:80]}")

print("\n" + "=" * 60)
