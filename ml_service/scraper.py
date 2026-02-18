import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin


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
        "/sport", "/iplayer", "/av"
    )
    if any(fragment in lower_path for fragment in bad_fragments):
        return False

    # require at least two segments (e.g., /news/world-123456)
    if path.count("/") < 2:
        return False

    return True


def _extract_article_text(html):
    soup = BeautifulSoup(html, "html.parser")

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


def fetch_posts_from_url(url, max_posts=20, min_words=60):
    """
    Fetches latest articles/posts text from a given URL (news site or blog)
    Returns a list of text contents (limited to max_posts)
    """
    try:
        max_posts = int(max_posts)
    except (TypeError, ValueError):
        max_posts = 20

    if max_posts <= 0:
        max_posts = 20

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; SourceTrustBot/1.0; +https://example.com)"
    }

    try:
        response = requests.get(url, timeout=10, headers=headers)
        if response.status_code != 200:
            print(f"Failed to fetch: {url} | Status code: {response.status_code}")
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
            text = _fetch_article_text(link, headers, timeout=10, min_words=min_words, seen=seen_text)
            if text:
                posts.append(text)
                if len(posts) >= max_posts:
                    break

        return posts[:max_posts]

    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []


# -------------------------------
# Example usage
# -------------------------------
if __name__ == "__main__":
    sample_url = "https://www.mathrubhumi.com/news/kerala"
    posts = fetch_posts_from_url(sample_url, max_posts=20)
    print(f"Fetched {len(posts)} posts:")
    for i, post in enumerate(posts, 1):
        print(f"{i}: {post[:100]}...")  # print first 100 chars
