import pandas as pd
import os


def analyze_csv(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return

    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # Check for required columns
    if 'ISBN-13' not in df.columns:
        print("Error: 'ISBN-13' column not found in the CSV.")
        return

    # Total rows
    total_rows = len(df)

    # Helper to identify N/A
    def is_na(val):
        v = str(val).strip().upper()
        return v in ['N/A', 'NAN', '', 'NONE', '0'] or pd.isna(val)

    # Calculate stats
    na_mask = df['ISBN-13'].apply(is_na)
    na_count = na_mask.sum()
    found_count = total_rows - na_count

    # Calculate percentage
    success_rate = (found_count / total_rows * 100) if total_rows > 0 else 0

    # Print Report
    print("\n" + "=" * 40)
    print("      BOOK DATA ANALYSIS REPORT")
    print("=" * 40)
    print(f"Target File: {file_path}")
    print("-" * 40)
    print(f"Total Books Processed:    {total_rows}")
    print(f"ISBN-13 Successfully Found: {found_count}")
    print(f"Remaining 'N/A' ISBNs:      {na_count}")
    print(f"Success Rate:              {success_rate:.1f}%")
    print("-" * 40)

    if na_count > 0:
        print("\nRemaining N/A titles:")
        na_titles = df[na_mask]['TITLE'].tolist()
        for i, title in enumerate(na_titles, 1):
            print(f"  {i}. {title[:]}...")

    print("=" * 40 + "\n")


if __name__ == '__main__':
    # Change this filename to the one you want to analyze
    filename = 'scraped_books_final.csv'
    analyze_csv(filename)