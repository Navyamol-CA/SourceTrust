import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import re
from newspaper import Article

# Number of valid articles after which we stop early to reduce latency
EARLY_EXIT_VALID_ARTICLES = 3

# Error message for network failures (no fallback content, no score calculated)
NETWORK_ERROR_MESSAGE = (
    "Network Error: Could not connect to the source. "
    "Please check your internet and try again."
)


class NetworkFetchError(Exception):
    """Raised when content cannot be fetched due to network/DNS/timeout issues."""

    def __init__(self, message=NETWORK_ERROR_MESSAGE):
        super().__init__(message)
        self.message = message


class SourceBlockedError(Exception):
    """Raised when the source is blocked (e.g. 401/403) and content is not accessible."""

    def __init__(self, message="Source appears to be blocked or requires authentication."):
        super().__init__(message)
        self.message = message


def _clean_text(s):
    return " ".join(s.split()).strip()


def _should_keep(text, min_words, seen):
    if not text:
        return False
    if len(text.split()) < min_words:
        return False
    key = text[:160].lower()
    if key in seen:
        return False
    seen.add(key)
    return True


def _normalize_url(base_url, href):
    if not href:
        return None
    href = href.strip()
    if href.startswith(("mailto:", "javascript:", "tel:")):
        return None
    full = urljoin(base_url, href)
    full = full.split("#")[0]
    parsed = urlparse(full)
    if parsed.scheme not in ("http", "https"):
        return None
    # drop query params to reduce duplicates
    full = parsed._replace(query="").geturl()
    return full


def _same_domain(base_netloc, url):
    try:
        netloc = urlparse(url).netloc.lower()
    except Exception:
        return False
    if not netloc:
        return False
    base = base_netloc.lstrip("www.")
    net = netloc.lstrip("www.")
    return net == base or net.endswith("." + base)


def _looks_like_article_url(url):
    """
    Check if URL looks like an article/news page
    """
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in ("http", "https"):
        return False

    path = (parsed.path or "").rstrip("/")
    if not path:
        return False

    lower_path = path.lower()

    bad_ext = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".mp3")
    if lower_path.endswith(bad_ext):
        return False

    bad_fragments = (
        "/live", "/video", "/audio", "/podcast", "/programmes", "/topics",
        "/newsletters", "/signin", "/login", "/account", "/contact",
        "/about", "/help", "/privacy", "/terms", "/cookies", "/weather",
        "/sport", "/iplayer", "/av", "/category", "/tag", "/author"
    )
    if any(fragment in lower_path for fragment in bad_fragments):
        return False

    # Good indicators for article URLs
    good_indicators = (
        "/article", "/news", "/story", "/post", "/blog", "/report",
        "/202", "/202", "/202", "/202", "/202",  # Years 2020-2024
        "/-20",  # URLs with dates like /article-2023-01-15
    )
    
    # If it has good indicators, it's likely an article
    if any(indicator in lower_path for indicator in good_indicators):
        return True
    
    # If path has numbers and is reasonably long, likely an article
    if any(char.isdigit() for char in path) and path.count("/") >= 2:
        return True
    
    # If path is long and has multiple segments, likely an article
    if len(path) > 20 and path.count("/") >= 2:
        return True

    return True


def _extract_article_text(html):
    """
    Legacy HTML-based extraction used as a fallback when newspaper3k fails.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Site-specific containers (helps with sites like NDTV blogs)
    ndtv_containers = [
        soup.find("div", id="ins_storybody"),
        soup.find("div", class_="story__content"),
        soup.find("div", class_="sp-cn-ins_story-body"),
    ]
    paragraphs = []
    for container in ndtv_containers:
        if container:
            paragraphs = container.find_all("p")
            if paragraphs:
                break

    # Generic fallbacks
    if not paragraphs:
        article = soup.find("article")
        if article:
            paragraphs = article.find_all("p")
        else:
            main = soup.find("main")
            if main:
                paragraphs = main.find_all("p")
            else:
                paragraphs = soup.find_all("p")
    
    text_parts = []
    for p in paragraphs:
        t = p.get_text(" ", strip=True)
        if t:
            text_parts.append(t)
    
    return _clean_text(" ".join(text_parts))


def _fetch_article_text(url, headers, timeout, min_words, seen):
    """
    Fetch a single article using newspaper3k as the primary extractor,
    with a BeautifulSoup-based fallback. This is shared by standard
    websites and blog platforms.
    """
    # First try newspaper3k for robust article parsing
    try:
        article = Article(url)
        article.download()
        article.parse()
        text = _clean_text(article.text or "")
        if _should_keep(text, min_words, seen):
            return text
    except Exception:
        # Fall back to manual extraction below
        pass
    
    # Fallback: manual HTML parsing
    try:
        response = requests.get(url, timeout=timeout, headers=headers)
        if response.status_code != 200:
            return None
        text = _extract_article_text(response.text)
        if _should_keep(text, min_words, seen):
            return text
        return None
    except Exception:
        return None


def _handle_youtube_channel(url, max_posts=20):
    """
    Extract YouTube channel description and recent video titles
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code in (401, 403):
            print(f"YouTube channel blocked or unauthorized: {url} | Status code: {response.status_code}")
            raise SourceBlockedError()
        if response.status_code != 200:
            return []
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extract channel description
        description_meta = soup.find("meta", {"name": "description"})
        description = description_meta.get("content", "") if description_meta else ""
        
        # Extract video titles
        videos = []
        video_elements = soup.find_all("a", {"id": "video-title-link"})
        
        for video in video_elements[:max_posts]:
            title_elem = video.find("span", {"id": "video-title"})
            if title_elem:
                title = title_elem.get_text(" ", strip=True)
                if len(title.split()) >= 3:  # Minimum words
                    videos.append(title)
        
        # Combine description and video titles
        content = [description] if description else []
        content.extend(videos)
        
        return content[:max_posts]

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.RequestException):
        raise NetworkFetchError()
    except Exception as e:
        print(f"YouTube extraction failed: {e}")
        return []


def _handle_facebook_page(url, max_posts=20):
    """
    Extract visible public text from Facebook page
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code in (401, 403):
            print(f"Facebook page blocked or unauthorized: {url} | Status code: {response.status_code}")
            raise SourceBlockedError()
        if response.status_code != 200:
            return []
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extract visible text content
        content = []
        
        # Try different selectors for Facebook content
        selectors = [
            "[data-testid='story-subtitle']",
            "[data-testid='post_message']",
            ".userContent",
            "._5pbx",
            "._1dwg",
            "p"
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for elem in elements:
                text = elem.get_text(" ", strip=True)
                if text and len(text.split()) >= 3:
                    content.append(text)
            
            if len(content) >= max_posts:
                break
        
        return content[:max_posts]

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.RequestException):
        raise NetworkFetchError()
    except Exception as e:
        print(f"Facebook extraction failed: {e}")
        return []


def _handle_instagram_profile(url, max_posts=20):
    """
    Extract bio and visible captions from Instagram profile
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code in (401, 403):
            print(f"Instagram profile blocked or unauthorized: {url} | Status code: {response.status_code}")
            raise SourceBlockedError()
        if response.status_code != 200:
            return []
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        content = []
        
        # Extract bio/description
        bio_meta = soup.find("meta", {"property": "og:description"})
        if bio_meta:
            bio = bio_meta.get("content", "")
            if bio and len(bio.split()) >= 3:
                content.append(bio)
        
        # Extract captions from script data (Instagram often stores data in scripts)
        scripts = soup.find_all("script")
        for script in scripts:
            script_text = script.string or ""
            # Look for caption patterns in script
            caption_matches = re.findall(r'"caption":"([^"]+)"', script_text)
            for caption in caption_matches:
                # Clean up escaped characters
                caption = caption.replace('\\', '').replace('\\n', ' ')
                if len(caption.split()) >= 3:
                    content.append(caption)
                
                if len(content) >= max_posts:
                    break
            
            if len(content) >= max_posts:
                break
        
        return content[:max_posts]

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.RequestException):
        raise NetworkFetchError()
    except Exception as e:
        print(f"Instagram extraction failed: {e}")
        return []


def _handle_blog_platform(url, max_posts=20):
    """
    Extract posts from blog platforms (blogspot, wordpress, etc.)
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code in (401, 403):
            print(f"Blog platform blocked or unauthorized: {url} | Status code: {response.status_code}")
            raise SourceBlockedError()
        if response.status_code != 200:
            return []
        
        soup = BeautifulSoup(response.text, "html.parser")
        base_netloc = urlparse(url).netloc.lower()

        candidate_links = []
        seen_links = set()
        max_links = max(max_posts * 6, 60)

        for a in soup.find_all("a", href=True):
            full = _normalize_url(url, a.get("href"))
            if not full:
                continue
            if not _same_domain(base_netloc, full):
                continue
            if not _looks_like_article_url(full):
                continue
            if full in seen_links:
                continue
            seen_links.add(full)
            candidate_links.append(full)
            if len(candidate_links) >= max_links:
                break

        posts = []
        seen_text = set()

        for link in candidate_links:
            text = _fetch_article_text(link, headers, timeout=3, min_words=60, seen=seen_text)
            if text:
                posts.append(text)
                # Early exit once we have enough valid articles
                if len(posts) >= EARLY_EXIT_VALID_ARTICLES:
                    break
                if len(posts) >= max_posts:
                    break

        # If no posts found, extract from main page
        if not posts:
            main_text = _extract_article_text(response.text)
            if main_text and len(main_text.split()) >= 60:
                posts.append(main_text)

        return posts[:max_posts]

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.RequestException):
        raise NetworkFetchError()
    except Exception as e:
        print(f"Blog extraction failed: {e}")
        return []


def fetch_posts_from_url(url, max_posts=10, min_words=40):
    """
    Fetches latest articles/posts text from a given URL with social media support
    Returns a list of text contents (limited to max_posts)
    """
    try:
        max_posts = int(max_posts)
    except (TypeError, ValueError):
        max_posts = 10

    if max_posts <= 0:
        max_posts = 10

    try:
        # Detect URL type and use appropriate handler
        parsed_url = urlparse(url.lower())
        domain = parsed_url.netloc
        
        # Social media handlers
        if 'youtube.com' in domain:
            print(f"Detected YouTube URL: {url}")
            posts = _handle_youtube_channel(url, max_posts)
        elif 'facebook.com' in domain:
            print(f"Detected Facebook URL: {url}")
            posts = _handle_facebook_page(url, max_posts)
        elif 'instagram.com' in domain:
            print(f"Detected Instagram URL: {url}")
            posts = _handle_instagram_profile(url, max_posts)
        elif any(platform in domain for platform in ['blogspot.com', 'wordpress.com', 'blog', 'wp']):
            print(f"Detected blog platform URL: {url}")
            posts = _handle_blog_platform(url, max_posts)
        else:
            # Standard news website handling
            print(f"Detected standard website URL: {url}")
            posts = _handle_standard_website(url, max_posts, min_words)
    except SourceBlockedError:
        return {"error": "source_blocked"}
    except NetworkFetchError:
        return {"error": "network_issue"}

    # Do NOT use fallback content when fetch fails - return empty so app returns error
    if not posts:
        print(f"No content extracted from {url}")
        return []

    print(f"Successfully extracted {len(posts)} posts from {url}")
    return posts[:max_posts]


def _handle_standard_website(url, max_posts=20, min_words=60):
    """
    Handle standard news websites (original functionality)
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code in (401, 403):
            print(f"Source blocked or unauthorized: {url} | Status code: {response.status_code}")
            raise SourceBlockedError()
        if response.status_code != 200:
            print(f"Failed to fetch: {url} | Status code: {response.status_code}")
            # Treat other non-200 responses as non-fatal fetch failures with no content
            return []

        soup = BeautifulSoup(response.text, "html.parser")
        base_netloc = urlparse(url).netloc.lower()

        candidate_links = []
        seen_links = set()
        max_links = max(max_posts * 6, 60)

        for a in soup.find_all("a", href=True):
            full = _normalize_url(url, a.get("href"))
            if not full:
                continue
            if not _same_domain(base_netloc, full):
                continue
            if not _looks_like_article_url(full):
                continue
            if full in seen_links:
                continue
            seen_links.add(full)
            candidate_links.append(full)
            if len(candidate_links) >= max_links:
                break

        posts = []
        seen_text = set()

        # If no articles found, try to extract text from main page
        if not candidate_links:
            print("No article links found, trying main page content...")
            main_text = _extract_article_text(response.text)
            if main_text and len(main_text.split()) >= min_words:
                posts.append(main_text)
                return posts

        for link in candidate_links:
            text = _fetch_article_text(link, headers, timeout=3, min_words=min_words, seen=seen_text)
            if text:
                posts.append(text)
                # Early exit once we have enough valid articles
                if len(posts) >= EARLY_EXIT_VALID_ARTICLES:
                    break
                if len(posts) >= max_posts:
                    break

        return posts

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.RequestException):
        raise NetworkFetchError()
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []


# -------------------------------
# Example usage
# -------------------------------
if __name__ == "__main__":
    sample_url = "https://www.mathrubhumi.com/news/kerala"
    posts = fetch_posts_from_url(sample_url, max_posts=10)
    print(f"Fetched {len(posts)} posts:")
    for i, post in enumerate(posts, 1):
        print(f"{i}: {post[:100]}...")  # print first 100 chars
