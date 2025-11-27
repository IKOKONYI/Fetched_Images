import os
import requests
from urllib.parse import urlparse
from requests.exceptions import RequestException

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def filename_from_url(url, resp):
    # Try Content-Disposition header first
    cd = resp.headers.get('content-disposition')
    if cd and 'filename=' in cd:
        return cd.split('filename=')[-1].strip(' "')
    # Fallback to last path segment
    path = urlparse(url).path
    name = os.path.basename(path)
    return name or 'downloaded_image'

def download_image(url, folder='Fetched_Images'):
    ensure_dir(folder)
    try:
        with requests.get(url, stream=True, timeout=10) as r:
            r.raise_for_status()
            ctype = r.headers.get('Content-Type', '')
            if not ctype.startswith('image/'):
                return False, f'URL did not return an image. Content-Type: {ctype}'
            fname = filename_from_url(url, r)
            out_path = os.path.join(folder, fname)
            with open(out_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
        return True, out_path
    except RequestException as e:
        return False, f'Network error: {e}'
    except OSError as e:
        return False, f'File error: {e}'

if __name__ == '__main__':
    url = input('Enter image URL: ').strip()
    success, info = download_image(url)
    if success:
        print(f'Success: saved to {info}')
    else:
        print(f'Failed: {info}')
