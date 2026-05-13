# Beginner's Guide to Using the Book ISBN Scraper

This guide will help you set up and run the book scraper, even if you don't have a technical background. This tool automatically visits website links from a Google Sheet and finds the **ISBN-13** code for each book.

---

## 1. Prerequisites
Before you start, make sure you have the following installed on your computer:
* **Python**: Download it from [python.org](https://www.python.org/downloads/). During installation, **make sure to check the box that says "Add Python to PATH"**.
* **Internet Connection**: The script needs to access Google Sheets and Amazon.

---

## 2. Setting Up the Tool
1.  **Download the Files**: Ensure you have `main.py` and `run.bat` in the same folder on your computer.
2.  **Install Requirements**: Double-click the `run.bat` file. It will automatically install the necessary "helper" programs (`pandas`, `requests`, and `beautifulsoup4`) needed to run the scraper.

---

## 3. How to Change the Source Google Sheet
If you want the script to read from a **different Google Sheet**, follow these steps:

1.  Open your Google Sheet in your web browser.
2.  Look at the address bar (the URL). It will look something like this:
    `https://docs.google.com/spreadsheets/d/1cILLDADpnFSoLcIgtalPVcV9ozAY5wjklK151LhbCRQ/edit#gid=0`
3.  Copy the long string of letters and numbers between `/d/` and `/edit`. In this example, it is:
    `1cILLDADpnFSoLcIgtalPVcV9ozAY5wjklK151LhbCRQ`
4.  Right-click the `main.py` file and select **Edit with Notepad** (or any text editor).
5.  Find the line that says:
    `sheet_id = "1cILLDADpnFSoLcIgtalPVcV9ozAY5wjklK151LhbCRQ"`
6.  Replace the ID inside the quotes with your new copied ID.
7.  **Save the file (Ctrl+S)**.

---

## 4. How to Change the URL Column
If your Google Sheet changes and the website links move to a different column, you must tell the code where to look.

1.  Open `main.py` with Notepad.
2.  Find this line inside the `for` loop:
    `url = str(row[1])` - Line 55
3.  **The code counts columns starting from 0**:
    * If your links are in **Column A**, change it to `row[0]`.
    * If your links are in **Column B**, change it to `row[1]` (this is the current setting).
    * If your links are in **Column C**, change it to `row[2]`.
4.  **Save the file**.

---

## 5. Running the Scraper
1.  Double-click `run.bat`.
2.  A black window (command prompt) will open.
3.  You will see the script processing each book one by one.
4.  **Don't close the window** until it says "Process Finished".
5.  When finished, a new file named `scraped_books_live.csv` will appear in your folder. You can open this file with **Microsoft Excel**.

---

## Troubleshooting Tips
* **A lot of "N/A" results?** Amazon may be blocking the automated script. Try opening `main.py` and changing `time.sleep(0.5)` to `time.sleep(2.0)`. This makes the script slower but less likely to be blocked.
* **Window closes immediately?** There might be an error. Try running the script manually in a terminal to see the error message.
