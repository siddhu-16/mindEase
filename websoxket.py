# test_url.py - Run this to test your URL pattern
import re

# Your WebSocket URL pattern
pattern = r'ws/doctor_chat/(?P<doctor_id>\d+)/$'

# Test URLs
test_urls = [
    'ws/doctor_chat/3/',      # Should match
    'ws/doctor_chat/123/',    # Should match
    'ws/doctor_chat/',        # Should NOT match
    'ws/doctor_chat/abc/',    # Should NOT match
]

print("Testing URL pattern:", pattern)
print("-" * 40)

for url in test_urls:
    match = re.match(pattern, url)
    if match:
        print(f"✓ '{url}' MATCHES - doctor_id: {match.groupdict()['doctor_id']}")
    else:
        print(f"✗ '{url}' does NOT match")

print("-" * 40)
print("If all tests pass, the URL pattern is correct.")