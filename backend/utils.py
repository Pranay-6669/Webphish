import os
import re
import json
from urllib.parse import urlparse

# Define a list of known URL shortening domains
SHORTENING_SERVICES = {
    "bit.ly", "tinyurl.com", "goo.gl", "rebrand.ly", "t.co", "youtu.be",
    "ow.ly", "is.gd", "buff.ly", "adf.ly", "bit.do", "mcaf.ee", "su.pr"
}

# Define a list of common TLDs to check in path/subdomain
COMMON_TLDS = {
    "com", "org", "net", "edu", "gov", "mil", "co", "io", "info", "biz",
    "us", "uk", "ca", "de", "jp", "fr", "au", "cn", "ru", "br"
}

# Phishing keywords often present in path/subdomain
PHISH_HINTS = {
    "secure", "login", "signin", "verify", "account", "update", "banking",
    "webscr", "ebayisapi", "active", "login-paypal", "auth", "confirm"
}

def extract_url_features(url: str, medians: dict) -> dict:
    """
    Extracts structural features from a URL string and imputes content/traffic features 
    using the medians from the training dataset.
    """
    # 1. Normalize and parse URL
    original_url = url
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname or ""
        path = parsed.path or ""
        query = parsed.query or ""
        scheme = parsed.scheme or ""
    except Exception:
        hostname = ""
        path = ""
        query = ""
        scheme = "http"
        url = original_url

    # 2. Extract structural URL features
    length_url = len(url)
    length_hostname = len(hostname)
    
    # Check if hostname is IP
    ip_match = re.match(r'^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$', hostname)
    ip = 1 if ip_match else 0
    
    nb_dots = url.count('.')
    nb_hyphens = url.count('-')
    nb_at = url.count('@')
    nb_qm = url.count('?')
    nb_and = url.count('&')
    
    # nb_or: count of 'or' or '|'
    nb_or = url.count('|') + url.count('or')
    
    nb_eq = url.count('=')
    nb_underscore = url.count('_')
    nb_tilde = url.count('~')
    nb_percent = url.count('%')
    nb_slash = url.count('/')
    nb_star = url.count('*')
    nb_colon = url.count(':')
    nb_comma = url.count(',')
    nb_semicolumn = url.count(';')
    nb_dollar = url.count('$')
    nb_space = url.count(' ') + url.count('%20')
    nb_www = 1 if 'www' in hostname.lower() else 0
    nb_com = 1 if 'com' in url.lower() else 0
    
    # nb_dslash: double slash count
    nb_dslash = url.count('//')
    
    # http_in_path: http or https in path/query (not protocol)
    http_in_path = 1 if 'http' in path.lower() or 'http' in query.lower() else 0
    
    # https_token: https in hostname or path/query as a token (not protocol)
    clean_url_no_proto = url[8:] if url.startswith('https://') else url[7:]
    https_token = 1 if 'https' in clean_url_no_proto.lower() else 0

    # Digits ratio
    digits_url = sum(c.isdigit() for c in url)
    ratio_digits_url = digits_url / length_url if length_url > 0 else 0.0
    
    digits_host = sum(c.isdigit() for c in hostname)
    ratio_digits_host = digits_host / length_hostname if length_hostname > 0 else 0.0
    
    # punycode (xn--)
    punycode = 1 if 'xn--' in hostname.lower() else 0
    
    # port
    port = 1 if parsed.port is not None else 0
    
    # TLD in path or subdomain
    tld_in_path = 0
    tld_in_subdomain = 0
    for tld in COMMON_TLDS:
        if tld in path.lower():
            tld_in_path = 1
        # Check subdomains (excluding primary domain)
        parts = hostname.split('.')
        if len(parts) > 2:
            subdomains = parts[:-2]
            if tld in ".".join(subdomains).lower():
                tld_in_subdomain = 1
                
    # abnormal subdomain
    abnormal_subdomain = 1 if len(hostname.split('.')) > 3 else 0
    
    # subdomains count
    parts = hostname.split('.')
    # if it starts with www, exclude it
    if len(parts) > 0 and parts[0] == 'www':
        nb_subdomains = max(0, len(parts) - 3)
    else:
        nb_subdomains = max(0, len(parts) - 2)
        
    # prefix_suffix (hyphen in hostname)
    prefix_suffix = 1 if '-' in hostname else 0
    
    # random domain heuristic (e.g. too many consonants or random look)
    # simple heuristic: if hostname has a very high ratio of unique chars, or is very long and weird
    random_domain = 0
    if length_hostname > 15:
        unique_chars = len(set(hostname))
        if unique_chars / length_hostname > 0.6:
            random_domain = 1

    # Shortener
    shortening_service = 1 if hostname.lower() in SHORTENING_SERVICES else 0
    
    # path extension checks (suspicious files like php, html, exe, etc.)
    path_extension = 0
    if path.lower().endswith(('.php', '.asp', '.aspx', '.js', '.exe', '.html', '.htm', '.cf')):
        path_extension = 1

    # Words raw splitting
    words_raw = re.split(r'[-_./?=&@]', url)
    words_raw = [w for w in words_raw if w]
    length_words_raw = len(words_raw)
    
    shortest_words_raw = min(len(w) for w in words_raw) if words_raw else 0
    longest_words_raw = max(len(w) for w in words_raw) if words_raw else 0
    avg_words_raw = sum(len(w) for w in words_raw) / length_words_raw if words_raw else 0
    
    host_words = re.split(r'[-_.]', hostname)
    host_words = [w for w in host_words if w]
    shortest_word_host = min(len(w) for w in host_words) if host_words else 0
    longest_word_host = max(len(w) for w in host_words) if host_words else 0
    avg_word_host = sum(len(w) for w in host_words) / len(host_words) if host_words else 0
    
    path_words = re.split(r'[-_./?=&@]', path)
    path_words = [w for w in path_words if w]
    shortest_word_path = min(len(w) for w in path_words) if path_words else 0
    longest_word_path = max(len(w) for w in path_words) if path_words else 0
    avg_word_path = sum(len(w) for w in path_words) / len(path_words) if path_words else 0

    # Phish hints count
    phish_hints = sum(1 for hint in PHISH_HINTS if hint in url.lower())
    
    # Char repeat check (checks if letters are repeated e.g. paypalll)
    # 1 if any letter repeats 3+ times in a row
    char_repeat = 1 if re.search(r'([a-zA-Z0-9])\1\1', url) else 0

    # Initialize feature dict
    features = {}

    # Define list of features we just extracted
    extracted_features = {
        "length_url": length_url,
        "length_hostname": length_hostname,
        "ip": ip,
        "nb_dots": nb_dots,
        "nb_hyphens": nb_hyphens,
        "nb_at": nb_at,
        "nb_qm": nb_qm,
        "nb_and": nb_and,
        "nb_or": nb_or,
        "nb_eq": nb_eq,
        "nb_underscore": nb_underscore,
        "nb_tilde": nb_tilde,
        "nb_percent": nb_percent,
        "nb_slash": nb_slash,
        "nb_star": nb_star,
        "nb_colon": nb_colon,
        "nb_comma": nb_comma,
        "nb_semicolumn": nb_semicolumn,
        "nb_dollar": nb_dollar,
        "nb_space": nb_space,
        "nb_www": nb_www,
        "nb_com": nb_com,
        "nb_dslash": nb_dslash,
        "http_in_path": http_in_path,
        "https_token": https_token,
        "ratio_digits_url": ratio_digits_url,
        "ratio_digits_host": ratio_digits_host,
        "punycode": punycode,
        "port": port,
        "tld_in_path": tld_in_path,
        "tld_in_subdomain": tld_in_subdomain,
        "abnormal_subdomain": abnormal_subdomain,
        "nb_subdomains": nb_subdomains,
        "prefix_suffix": prefix_suffix,
        "random_domain": random_domain,
        "shortening_service": shortening_service,
        "path_extension": path_extension,
        "length_words_raw": length_words_raw,
        "char_repeat": char_repeat,
        "shortest_words_raw": shortest_words_raw,
        "shortest_word_host": shortest_word_host,
        "shortest_word_path": shortest_word_path,
        "longest_words_raw": longest_words_raw,
        "longest_word_host": longest_word_host,
        "longest_word_path": longest_word_path,
        "avg_words_raw": avg_words_raw,
        "avg_word_host": avg_word_host,
        "avg_word_path": avg_word_path,
        "phish_hints": phish_hints
    }

    # Fill feature dictionary following the exact list of features from metadata
    for feature in medians.keys():
        if feature in extracted_features:
            features[feature] = extracted_features[feature]
        else:
            # Impute complex web-page structure and domain traffic metrics
            features[feature] = medians[feature]
            
    return features
