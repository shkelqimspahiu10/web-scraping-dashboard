import requests
from bs4 import BeautifulSoup
import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime

DB_PATH = "scraping.db"

def get_engine():
    return create_engine(f"sqlite:///{DB_PATH}")

def scrape_books():
    base_url = "https://books.toscrape.com/catalogue/"
    url = "https://books.toscrape.com/catalogue/page-1.html"
    books = []

    print("Scraping books.toscrape.com...")

    for page in range(1, 6):
        url = f"https://books.toscrape.com/catalogue/page-{page}.html"
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            print(f"Failed to fetch page {page}")
            break

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.find_all("article", class_="product_pod")

        for article in articles:
            title = article.h3.a["title"]
            price = article.find("p", class_="price_color").text.strip()
            rating = article.p["class"][1]
            availability = article.find("p", class_="instock availability").text.strip()

            price_clean = float(price.replace("£", "").replace("Â", "").strip())

            rating_map = {
                "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5
            }
            rating_num = rating_map.get(rating, 0)

            books.append({
                "title": title,
                "price": price_clean,
                "rating": rating_num,
                "availability": availability,
                "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        print(f"Page {page} scraped — {len(articles)} books")

    df = pd.DataFrame(books)
    return df

def save_to_db(df):
    engine = get_engine()
    with engine.begin() as conn:
        df.to_sql("books", conn, if_exists="replace", index=False)
    print(f"Saved {len(df)} books to database")

def run():
    df = scrape_books()
    save_to_db(df)
    df.to_csv("books.csv", index=False)
    print("Done. books.csv saved.")
    return df

if __name__ == "__main__":
    run()