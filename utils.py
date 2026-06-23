# coding=utf-8
"""Shared utility functions extracted from esj.py to reduce code duplication."""
import hashlib
import os
import re
from io import BytesIO
from urllib.parse import urljoin, urlparse

import requests
import retrying

# Reusable constants
EMPTY_CONTENT_PLACEHOLDER = "<p>【空】</p>"
ILLEGAL_FILENAME_CHARS = r'[\\/:*?"<>|]'


def is_blank(text):
    """Check if text contains only whitespace characters (used 9+ times in esj.py)."""
    return len(re.sub(r'\s', '', text)) == 0


def sanitize_filename(name, max_length):
    """Remove illegal filesystem characters and truncate to max_length with ellipsis."""
    name = re.sub(ILLEGAL_FILENAME_CHARS, '', name)
    if len(name) > max_length:
        name = name[:max_length - 1] + '…'
    return name


def ensure_dirs(*dirs):
    """Create directories if they don't exist."""
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def validate_url_consistency(url, base_url, url_label):
    """
    Validate that a URL's netloc and scheme match the base_url.
    Returns an error message string if invalid, or None if valid.
    """
    parsed_base = urlparse(base_url)
    parsed_url = urlparse(url)
    if parsed_base.netloc != parsed_url.netloc or parsed_base.scheme != parsed_url.scheme:
        return f"请确保{url_label}、base_url的协议与域名一致"
    return None


def url_handler(url, base_url):
    """Normalize a URL: resolve relative URLs against base_url."""
    if url is None:
        return ""
    if not urlparse(url).scheme:
        return urljoin(base_url, url)
    return url


def content_or_placeholder(content):
    """Return content if non-blank, otherwise return the empty content placeholder."""
    if is_blank(content):
        return EMPTY_CONTENT_PLACEHOLDER
    return content


def calculate_sha256_hash(bytes_io_object):
    """Calculate a truncated SHA-256 hash (32 hex chars) for a bytes IO object."""
    bytes_io_object.seek(0)
    sha256_hash = hashlib.sha256()
    sha256_hash.update(bytes_io_object.read())
    return sha256_hash.hexdigest()[:32]


class DefaultResponse:
    """Placeholder response object used before an actual HTTP response is received."""

    def __init__(self):
        self.status_code = None

    def close(self):
        return


@retrying.retry(stop_max_attempt_number=3, wait_fixed=10 * 1000)
def retry_get(url, headers, timeout):
    """HTTP GET with automatic retry (3 attempts, 10s between)."""
    return requests.get(url, headers=headers, timeout=timeout)


def fetch_with_error_handling(url, headers, timeout, context=""):
    """
    Perform an HTTP GET with retries and standardized error handling.
    Returns (response, error_message). On success error_message is None.
    On failure response is a DefaultResponse with status_code=None.
    """
    r = DefaultResponse()
    error_msg = None
    try:
        r = retry_get(url, headers, timeout)
        r.raise_for_status()
    except requests.HTTPError as e:
        error_msg = f"*x*x*x*http错误{context}" + str(e)
        print(error_msg)
    except Exception as e:
        error_msg = f"*x*x*x*网络问题，请检测VPN等环境{context}" + str(e)
        print(error_msg)
    return r, error_msg
