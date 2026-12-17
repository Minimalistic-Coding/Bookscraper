# Books Catalog Scraper (`BeautifulSoup` + Multithreading)

A fast, multithreaded Python web scraper that extracts book details across paginated catalog pages and exports structured datasets to **CSV** or **Excel (`.xlsx`)**.

## Extracted Data Fields
For every product listing, the scraper visits the individual product detail page and extracts:
* **Name:** Full book title
* **Price:** Listed retail price
* **Rating:** Star rating out of five
* **Availability:** Stock status and available quantity
* **Description:** Full product summary
* **Cover:** Direct URL to the high-resolution cover image

## Sample Output (`sample data/sample_csv_output.csv`)

| Name | Price | Rating | Availability | Cover |
| :--- | :--- | :--- | :--- | :--- |
| A Light in the Attic | £51.77 | Rating: Three / Five | In stock (22 available) | `https://books.toscrape.com/media/cache/fe/72/fe72f0532301ec28892ae79a629a293c.jpg` |
| Tipping the Velvet | £53.74 | Rating: One / Five | In stock (20 available) | `https://books.toscrape.com/media/cache/08/e9/08e94f3731d7d6b760dfbfbc02ca5c62.jpg` |
| Soumission | £50.10 | Rating: One / Five | In stock (20 available) | `https://books.toscrape.com/media/cache/ee/cf/eecfe998905e455df12064dba399c075.jpg` |

*(Full product descriptions and additional rows are included in [`sample data/sample_csv_output.csv`](sample%20data/sample_csv_output.csv).)*

## Key Features
* **Parallel Execution:** Uses `ThreadPoolExecutor` to fetch catalog pages and individual product pages concurrently for high-speed extraction.
* **Memory-Efficient Streaming:** Uses Python generators (`yield`) to process pages without holding large HTML responses in memory.
* **Flexible Export Formats:** Supports UTF-8 encoded `.csv` (Excel-compatible) and `.xlsx` spreadsheets via `pandas`.
* **Command-Line Interface:** Configure page limits, output format, and filenames directly from the terminal using `argparse`.

## Setup & Usage

### 1. Clone the repository and install dependencies
```bash
git clone https://github.com/Minimalistic-Coding/Bookscraper.git
cd Bookscraper
pip install -r requirements.txt
```

### 2. Run the scraper
```bash
# Default: scrapes 1 page (20 books) and saves to books.csv
python bookscraper.py

# Scrape 5 pages (100 books) and export as an Excel file
python bookscraper.py --pages 5 --format xlsx

# Custom output filename using short flags
python bookscraper.py -p 3 -f csv -n sample_books
```

### CLI Options

| Flag | Short | Default | Description |
| :--- | :--- | :--- | :--- |
| `--pages` | `-p` | `1` | Number of catalog pages to scrape (20 items per page) |
| `--format` | `-f` | `csv` | Export file format (`csv` or `xlsx`) |
| `--name` | `-n` | `books` | Output filename without extension |
