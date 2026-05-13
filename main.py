import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import csv
import re


def get_isbn_from_soup(soup):
    """Deep search for ISBN-13 in various Amazon structures."""
    # 1. Search in the 'Product Details' list/table
    product_details = soup.get_text()
    # Pattern looks for '978' followed by 10 digits, allowing for dashes/spaces
    match = re.search(r'978[- ]?\d{1,5}[- ]?\d{1,7}[- ]?\d{1,7}[- ]?\d{1}', product_details)
    if match:
        clean_isbn = re.sub(r'[- ]', '', match.group(0))
        if len(clean_isbn) == 13:
            return clean_isbn

    # 2. Search specifically for the ISBN-13 label if the regex was too broad
    for element in soup.find_all(['li', 'tr', 'span']):
        text = element.get_text()
        if 'ISBN-13' in text:
            isbn_match = re.search(r'978[-0-9]{10,14}', text)
            if isbn_match:
                return isbn_match.group(0).replace('-', '')

    return "N/A"


def scrape_books_live():
    sheet_id = "1cILLDADpnFSoLcIgtalPVcV9ozAY5wjklK151LhbCRQ"
    csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    output_file = 'scraped_books_live.csv'

    print("Fetching data from Google Sheets...")
    df = pd.read_csv(csv_url, header=None)

    # Initialize file
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['TITLE', 'ISBN-13', 'URL'])

    # Real-world headers to reduce blocking
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Accept-Language": "en-US, en;q=0.5",
        "Referer": "https://www.google.com/"
    }

    print(f"Starting scrape of {len(df)} items...")

    for index, row in df.iterrows():
        sheet_title = str(row[0]) if not pd.isna(row[0]) else "N/A"
        url = str(row[1]) if not pd.isna(row[1]) else ""

        final_title = sheet_title
        isbn = "N/A"

        if url.startswith('http'):
            try:
                # Using a session can sometimes help with cookies/persistent headers
                response = requests.get(url, headers=headers, timeout=10)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')

                    # Try to get Title from page
                    title_tag = soup.select_one('#productTitle')
                    if title_tag:
                        final_title = title_tag.get_text().strip()

                    # Try to get ISBN
                    isbn = get_isbn_from_soup(soup)

                elif response.status_code == 503:
                    print(f"[{index + 1}] Amazon Blocked (503 Service Unavailable). Try a longer delay.")

            except Exception as e:
                print(f"[{index + 1}] Connection Error: {e}")

        # Write immediately
        with open(output_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([final_title, isbn, url])

        print(f"[{index + 1}] Saved: {final_title[:30]} | ISBN: {isbn}")

        time.sleep(0.5)


if __name__ == "__main__":
    scrape_books_live()