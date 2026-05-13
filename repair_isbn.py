import pandas as pd
import re
import csv
import os
import requests
import time

# --- CONFIGURATION ---
INPUT_FILE = 'scraped_books_live.csv'
OUTPUT_FILE = 'scraped_books_final.csv'


def ai_semantic_clean(title):
    """
    Acts as a 'Free AI' layer by semantically cleaning titles
    of Amazon 'noise' that breaks standard API searches.
    """
    t = str(title)
    # Remove text like 'Hardcover – July 1, 2021' or 'Paperback'
    t = re.sub(r'(?i)(hardcover|paperback|mass market|library binding|audiobook|kindle).*', '', t)
    # Remove dates like 'May 12 2020'
    t = re.sub(r'\b\d{4}\b', '', t)
    # Remove special characters but keep spaces
    t = re.sub(r'[^\w\s]', ' ', t)
    # Reduce multiple spaces to one
    return " ".join(t.split())


def isbn10_to_13(isbn10):
    if not isbn10 or len(isbn10) != 10: return None
    if not re.match(r'^\d{9}[\dX]$', isbn10): return None
    isbn13 = '978' + isbn10[:-1]
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(isbn13))
    check = (10 - (total % 10)) % 10
    return isbn13 + str(check)


def extract_from_url(url):
    if not isinstance(url, str): return None
    patterns = [r'/dp/([A-Z0-9]{10})', r'/product/([A-Z0-9]{10})', r'asin=([A-Z0-9]{10})']
    for p in patterns:
        match = re.search(p, url)
        if match: return match.group(1)
    return None


def ai_smart_search(title):
    """
    Layer 2: Uses Google's hidden 'relevance' search rather than strict 'intitle'.
    """
    clean_query = ai_semantic_clean(title)
    # We remove 'intitle:' to allow Google's AI to find the best match semantically
    url = f"https://www.googleapis.com/books/v1/volumes?q={clean_query}&maxResults=1"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            items = res.json().get('items', [])
            if items:
                v = items[0].get('volumeInfo', {})
                ids = v.get('industryIdentifiers', [])
                for i in ids:
                    if i.get('type') == 'ISBN_13': return i.get('identifier')
    except:
        pass
    return None


def repair_isbns():
    print('\n' + '=' * 60)
    print('      REPAIRING WITH SEMANTIC AI CLEANING LAYER')
    print('=' * 60)

    if not os.path.exists(INPUT_FILE):
        print(f"[ERROR] {INPUT_FILE} not found.")
        return

    df = pd.read_csv(INPUT_FILE)
    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(['TITLE', 'ISBN-13', 'URL'])

    stats = {'url': 0, 'ai_search': 0, 'missing': 0}

    for idx, row in df.iterrows():
        title, isbn, url = str(row['TITLE']), str(row['ISBN-13']).strip().upper(), str(row['URL'])

        if isbn not in ['N/A', 'NAN', '', 'NONE']:
            # Keep existing
            pass
        else:
            # 1. URL Math (The most reliable 'free' method)
            asin = extract_from_url(url)
            new_isbn = isbn10_to_13(asin)

            if new_isbn:
                isbn, stats['url'] = new_isbn, stats['url'] + 1
                print(f'https://www.match.com/ Row {idx + 1}: {new_isbn}')
            else:
                # 2. AI Semantic Search
                new_isbn = ai_smart_search(title)
                if new_isbn:
                    isbn, stats['ai_search'] = new_isbn, stats['ai_search'] + 1
                    print(f'[AI MATCH ] Row {idx + 1}: {new_isbn}')
                else:
                    print(f'[FAILED   ] Row {idx + 1}: No ID found for "{title[:30]}..."')
                    stats['missing'] += 1
            time.sleep(0.5)

        with open(OUTPUT_FILE, 'a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow([title, isbn, url])

    print('\n' + '=' * 60)
    print(f'Done! URL Recovered: {stats["url"]} | AI Recovered: {stats["ai_search"]}')
    print('=' * 60 + '\n')


if __name__ == '__main__':
    repair_isbns()