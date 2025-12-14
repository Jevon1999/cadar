"""
Path Detector - Auto-detect upload path dari common locations
"""

import requests
import re
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup

class PathDetector:
    def __init__(self, base_url, session=None, verbose=0):
        self.base_url = base_url
        self.session = session or requests.Session()
        self.verbose = verbose
        
        parsed = urlparse(base_url)
        self.scheme = parsed.scheme
        self.netloc = parsed.netloc
        self.path_prefix = parsed.path.rsplit('/', 1)[0] if '/' in parsed.path else ''
    
    def get_common_paths(self):
        """Return list of common upload paths."""
        paths = [
            '/uploads',
            '/upload',
            '/files',
            '/file',
            '/images',
            '/img',
            '/assets',
            '/assets/images',
            '/assets/files',
            '/public/uploads',
            '/public/files',
            '/media',
            '/content',
            '/data',
            '/tmp',
            '/static/uploads',
            '/static/files',
            '/storage',
            '/attachments',
            '/docs',
            '/documents',
            '/app/uploads',
            '/uploads/profile',
            '/uploads/avatar',
            '/profile/uploads',
            '/user/uploads',
            '/wp-content/uploads',
            '/sites/default/files',
            '/content/uploads',
            './uploads',
            '../uploads',
            '../../uploads',
        ]
        
        # Add relative paths based on current URL
        if self.path_prefix:
            paths.extend([
                f"{self.path_prefix}/uploads",
                f"{self.path_prefix}/files",
            ])
        
        return paths
    
    def parse_response_for_path(self, response_text, filename):
        """
        Parse HTML response untuk mencari upload path.
        Cari di img src, a href, atau success message.
        """
        try:
            soup = BeautifulSoup(response_text, 'html.parser')
            
            # 1. Cari di img src
            for img in soup.find_all('img'):
                src = img.get('src', '')
                if filename in src:
                    full_url = urljoin(self.base_url, src)
                    if self.verbose >= 1:
                        print(f"    [✓] Found in img src: {full_url}")
                    return True, full_url
            
            # 2. Cari di a href
            for link in soup.find_all('a'):
                href = link.get('href', '')
                if filename in href:
                    full_url = urljoin(self.base_url, href)
                    if self.verbose >= 1:
                        print(f"    [✓] Found in link href: {full_url}")
                    return True, full_url
            
            # 3. Cari dengan regex di text
            # Pattern: /path/to/filename atau http://domain/path/filename
            patterns = [
                rf'["\']([^"\']*{re.escape(filename)})["\']',
                rf'(https?://[^"\s]+{re.escape(filename)})',
                rf'(/[^\s"\'<>]+{re.escape(filename)})',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, response_text)
                if matches:
                    path = matches[0]
                    full_url = urljoin(self.base_url, path)
                    if self.verbose >= 1:
                        print(f"    [✓] Found via regex: {full_url}")
                    return True, full_url
            
            return False, None
            
        except Exception as e:
            if self.verbose >= 2:
                print(f"    [!] Error parsing response: {str(e)}")
            return False, None
    
    def test_path(self, path, filename):
        """Test if file exists at given path."""
        # Handle relative paths
        if path.startswith('./') or path.startswith('../'):
            # Resolve relative to current path
            base_path = self.path_prefix if self.path_prefix else ''
            path = path.replace('./', base_path + '/')
            path = path.replace('../', base_path.rsplit('/', 1)[0] + '/' if '/' in base_path else '/')
        
        test_url = f"{self.scheme}://{self.netloc}{path}/{filename}"
        
        try:
            response = self.session.get(test_url, timeout=5, allow_redirects=False)
            
            # Consider success if:
            # - 200 OK
            # - 403 Forbidden (file exists but can't access)
            # - Content-Type suggests file
            if response.status_code in [200, 403]:
                return True, test_url
            
            # Check content-type
            content_type = response.headers.get('Content-Type', '')
            if any(ct in content_type for ct in ['image/', 'application/', 'text/html']):
                if response.status_code == 200:
                    return True, test_url
            
            return False, None
            
        except Exception as e:
            if self.verbose >= 2:
                print(f"    [!] Error testing {test_url}: {str(e)}")
            return False, None
    
    def detect_path(self, filename, response_text=None):
        """
        Try to detect upload path by testing common locations.
        Returns (success, path, full_url)
        
        Args:
            filename: uploaded filename
            response_text: optional HTML response from upload to parse
        """
        if self.verbose >= 1:
            print(f"    [+] Detecting upload path for: {filename}")
        
        # 1. First, try parsing response if provided
        if response_text:
            if self.verbose >= 2:
                print(f"    [→] Parsing upload response...")
            success, url = self.parse_response_for_path(response_text, filename)
            if success:
                # Verify URL is accessible
                try:
                    verify = self.session.get(url, timeout=5)
                    if verify.status_code in [200, 403]:
                        return True, url.replace(f"/{filename}", ''), url
                except:
                    pass
        
        # 2. Try common paths
        common_paths = self.get_common_paths()
        
        for path in common_paths:
            if self.verbose >= 2:
                print(f"    [→] Trying: {path}")
            
            success, url = self.test_path(path, filename)
            
            if success:
                if self.verbose >= 1:
                    print(f"    [✓] Path detected: {path}")
                return True, path, url
        
        if self.verbose >= 1:
            print(f"    [✗] Path not detected")
        
        return False, None, None

if __name__ == "__main__":
    # Test
    detector = PathDetector("https://example.com", verbose=2)
    success, path, url = detector.detect_path("test.jpg")
    print(f"Success: {success}, Path: {path}, URL: {url}")
