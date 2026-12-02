"""
Test script to verify that Google Photos share links are working properly.
This script will check if the links are accessible without authentication.
"""

import json
import requests
from pathlib import Path
import time

def read_share_links_file():
    share_links_path = Path('./share_links.txt')
    if share_links_path.exists():
        with open(share_links_path, 'r') as f:
            return json.load(f)
    else:
        print('No share_links.txt file found')
        return {}

def test_share_link(url, filename):
    """Test if a share link is accessible"""
    try:
        print(f'Testing {filename}...')
        print(f'URL: {url}')
        
        # Make a request to the share link
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        
        print(f'Status code: {response.status_code}')
        print(f'Final URL: {response.url}')
        
        if response.status_code == 200:
            # Check if the page contains authentication prompts
            content = response.text.lower()
            if 'sign in' in content or 'log in' in content or 'authentication' in content:
                print('❌ Link requires authentication')
                return False
            else:
                print('✅ Link is accessible without authentication')
                return True
        else:
            print(f'❌ Link returned status code {response.status_code}')
            return False
            
    except requests.exceptions.RequestException as e:
        print(f'❌ Error testing link: {e}')
        return False

def test_all_share_links():
    """Test all share links in the file"""
    share_links = read_share_links_file()
    
    if not share_links:
        print('No share links found to test')
        return
    
    print(f'Testing {len(share_links)} share links...\n')
    
    working_links = 0
    broken_links = 0
    
    for filename, url in share_links.items():
        if test_share_link(url, filename):
            working_links += 1
        else:
            broken_links += 1
        
        print('-' * 50)
        time.sleep(1)  # Be nice to Google's servers
    
    print(f'\n=== TEST RESULTS ===')
    print(f'Working links: {working_links}')
    print(f'Broken links: {broken_links}')
    print(f'Total tested: {len(share_links)}')
    
    if broken_links > 0:
        print(f'\n⚠️  {broken_links} links need to be updated. Run update_share_links.py to fix them.')

if __name__ == "__main__":
    test_all_share_links() 