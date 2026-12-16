from bs4 import BeautifulSoup
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import pandas as pd

def requester(url=None):

	base_url = "https://books.toscrape.com/"

	source_url = base_url

	if url:
		source_url = base_url + url

	try:
		response = requests.get(source_url, timeout=10)
		if response.ok:
			response.encoding = "utf-8"
			return response.text
	except:
		return None

def scraper(response):

	local_url = "https://books.toscrape.com"

	if not response:
		return

	soup = BeautifulSoup(response, 'lxml')

	all_books = soup.find_all("li", class_="col-xs-6 col-sm-4 col-md-3 col-lg-3")

	all_books = [f"catalogue/{link.a.get('href').replace('catalogue/', '')}" for link in all_books]

	with ThreadPoolExecutor() as exe:
		print(f"    [BOOKS] Fetching {len(all_books)} book pages in parallel...")
		resultant_response = exe.map(requester, all_books)

	for url in resultant_response:
		if not url:
			continue

		book = BeautifulSoup(url, 'lxml')

		# Scraping Book Name, Price, Availability, Rating:
		try:
			book_info = book.find("div", "col-sm-6 product_main")
			book_name = book_info.h1.text
			book_price = book_info.find('p', class_="price_color").text
			availability = book.find("p", class_= "instock availability").text.strip()
			rating = book.find("p", class_="star-rating").get('class')[-1:]
			rating = f"Rating: {rating[0]} / Five"
		except:
			if book_info is None:
				book_name = None
				book_price = None
				availability = None
				rating = None

		# Scraping Book's Description:
		try:
			book_description = book.find("div", id="product_description")
			if book_description:
				book_description = book_description.find_next_sibling().text[:-7]
		except:
			book_description = None

		# Scraping Book Image URL
		try:
			book_image = book.find('div', class_="item active").img.get("src")
			if book_image:
				book_image = book_image.split('.')[-2:]
				book_image = ".".join(book_image)
				book_image = local_url + book_image
		except:
			book_image = None

		book_data = {
			'name': book_name,
			'price': book_price,
			'rating': rating,
			'availability': availability,
			'description': book_description,
			'cover': book_image
		}

		yield book_data
		
def main_scraper(response, num_of_pages):
	if not response:
		return

	soup = BeautifulSoup(response, 'lxml')

	total_pages = soup.find("li", class_="current").text.strip()[-2:]

	if 0 < num_of_pages <= int(total_pages):

		page_links = [f"catalogue/page-{num}.html" for num in range(1, num_of_pages + 1)]

		with ThreadPoolExecutor() as exe:
			print(f"\n[INFO] Fetching {len(page_links)} pages in parallel...")
			future_to_page = {exe.submit(requester, url): url for url in page_links}
			for future in as_completed(future_to_page):
				page_url = future_to_page[future]
				page_response = future.result()
				yield from scraper(page_response)

def saver(scraped_data, save_as="csv", filename="books"):
    books_list = list(scraped_data)
    if not books_list:
        print("No data found to scrape!")
        return

    if save_as == "xlsx":
        df = pd.DataFrame(books_list)
        df.to_excel(filename + ".xlsx", index=False, sheet_name="Books")
        print(f"Successfully saved {len(books_list)} books to {filename}.xlsx!")
        return

    fieldnames = ["name", "price", "rating", "availability", "description", "cover"]

    with open(filename + ".csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books_list)

    print(f"Successfully saved {len(books_list)} books to {filename}.csv!")

import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape book details from Books to Scrape.")
    parser.add_argument("-p", "--pages", type=int, default=1, help="Number of pages to scrape (1-50, 20 books per page)")
    parser.add_argument("-f", "--format", choices=["csv", "xlsx"], default="csv", help="Output file format (csv or xlsx)")
    parser.add_argument("-n", "--name", default="books", help="Output filename without extension")
    
    args = parser.parse_args()

    data = main_scraper(requester(), num_of_pages=args.pages)
    saver(data, save_as=args.format, filename=args.name)
