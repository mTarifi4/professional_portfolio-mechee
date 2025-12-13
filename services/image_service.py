import os
import logging
import requests
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

STATIC_IMAGES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images')


def ensure_images_dir():
    """Ensure the static/images directory exists."""
    os.makedirs(STATIC_IMAGES_DIR, exist_ok=True)


def download_image(url: str, filename: str) -> bool:
    """
    Download an image from a URL and save it to static/images.
    
    Args:
        url: The external URL to download from
        filename: The local filename to save as
        
    Returns:
        True if successful, False otherwise
    """
    if not url or not filename:
        return False
    
    ensure_images_dir()
    filepath = os.path.join(STATIC_IMAGES_DIR, filename)
    
    if os.path.exists(filepath):
        return True
    
    try:
        logger.info(f"Downloading image: {filename} from {url}")
        response = requests.get(url, timeout=30, stream=True)
        response.raise_for_status()
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info(f"Successfully downloaded: {filename}")
        return True
        
    except requests.RequestException as e:
        logger.warning(f"Failed to download image {filename}: {e}")
        return False
    except IOError as e:
        logger.warning(f"Failed to save image {filename}: {e}")
        return False


def get_filename_from_url(url: str) -> str | None:
    """Extract a filename from a URL."""
    parsed = urlparse(url)
    path = parsed.path
    return os.path.basename(path) if path else None


def download_and_cache_image(image_ref: str | None, image_link: str | None) -> str | None:
    """
    Ensure an image is available locally. Downloads if needed.
    
    Args:
        image_ref: The local filename reference
        image_link: The external URL fallback
        
    Returns:
        The local image_ref to use, or None if unavailable
    """
    if not image_ref and not image_link:
        return None
    
    filepath = os.path.join(STATIC_IMAGES_DIR, image_ref) if image_ref else None
    
    if filepath and os.path.exists(filepath):
        return image_ref
    
    if image_link:
        target_filename = image_ref or get_filename_from_url(image_link)
        if target_filename:
            if download_image(image_link, target_filename):
                return target_filename
    
    return None
