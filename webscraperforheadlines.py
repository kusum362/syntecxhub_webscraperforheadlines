import requests
from bs4 import BeautifulSoup
import pandas as pd
import argparse
import time
import logging
import sys

# ------------------- Logging Setup -------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

# ------------------- Scraper Functions -------------------

def fetch_bbc(keyword=None):
    url = "https://www.bbc.com/news"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        logging.error(f"Error fetching BBC: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    headlines = []

    for item in soup.select("h3"):
        title = item.get_text().strip()
        link_tag = item.find_parent("a")
        link = f"https://www.bbc.com{link_tag['href']}" if link_tag else url

        if keyword and keyword.lower() not in title.lower():
            continue

        headlines.append({
            "title": title,
            "url": link,
            "source": "BBC"
        })

    logging.info(f"Fetched {len(headlines)} BBC headlines")
    time.sleep(2)
    return headlines


def fetch_cnn(keyword=None):
    url = "https://edition.cnn.com/world"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        logging.error(f"Error fetching CNN: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    headlines = []

    for item in soup.select("h3.cd__headline"):
        title = item.get_text().strip()
        link_tag = item.find("a")
        link = f"https://edition.cnn.com{link_tag['href']}" if link_tag else url

        if keyword and keyword.lower() not in title.lower():
            continue

        headlines.append({
            "title": title,
            "url": link,
            "source": "CNN"
        })

    logging.info(f"Fetched {len(headlines)} CNN headlines")
    time.sleep(2)
    return headlines


def fetch_hackernews(keyword=None):
    url = "https://news.ycombinator.com/"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        logging.error(f"Error fetching Hacker News: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    headlines = []

    for item in soup.select("a.storylink"):
        title = item.get_text().strip()
        link = item['href']

        if keyword and keyword.lower() not in title.lower():
            continue

        headlines.append({
            "title": title,
            "url": link,
            "source": "Hacker News"
        })

    logging.info(f"Fetched {len(headlines)} Hacker News headlines")
    time.sleep(2)
    return headlines

# ------------------- Output Function -------------------

def save_data(data, filename, file_format="csv"):
    df = pd.DataFrame(data)
    try:
        if file_format == "csv":
            df.to_csv(filename, index=False)
        elif file_format == "json":
            df.to_json(filename, orient="records", indent=4)
        elif file_format == "excel":
            df.to_excel(filename, index=False)
        logging.info(f"Saved data to {filename}")
    except Exception as e:
        logging.error(f"Error saving file: {e}")

# ------------------- Main CLI -------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Web Scraper for News Headlines")
    parser.add_argument("--sources", nargs="+", choices=["bbc", "cnn", "hn"], default=["bbc"],
                        help="News sources: bbc, cnn, hn (Hacker News)")
    parser.add_argument("--keyword", type=str, default=None, help="Filter headlines by keyword")
    parser.add_argument("--output", type=str, default="output/news.csv", help="Output file path")
    parser.add_argument("--format", choices=["csv", "json", "excel"], default="csv", help="Output format")
    args = parser.parse_args()

    all_headlines = []

    if "bbc" in args.sources:
        all_headlines += fetch_bbc(args.keyword)
    if "cnn" in args.sources:
        all_headlines += fetch_cnn(args.keyword)
    if "hn" in args.sources:
        all_headlines += fetch_hackernews(args.keyword)

    if not all_headlines:
        logging.warning("No headlines fetched!")
    else:
        save_data(all_headlines, args.output, args.format)

    logging.info("Scraping completed!")