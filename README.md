# Yelp Review Scraper

This project demonstrates practical web‑scraping skills by collecting real‑world data from **Yelp** for a single restaurant with a large number of reviews. It uses **Selenium** to control Chrome and **BeautifulSoup** to parse the HTML, then saves all reviews into a structured **CSV** file for further analysis.

## What the project does

- Opens a Yelp business page in a real Chrome browser.
- Navigates through the paginated list of reviews.
- Extracts, for each review:
  - username
  - user location
  - date of the review
  - star rating
  - free‑text review
- Saves everything to a CSV file named like:
  - `data/reviews_YYYYMMDD-HHMMSS.csv`

This gives you a clean dataset you can analyse (ratings, sentiment, trends, etc.) or feed into machine‑learning models.

## Project structure

    .
    ├── main.py                        # Entry point: choose URL + number of pages to scrape
    ├── scrape_yelp.py                 # Main scraping logic with Selenium + BeautifulSoup
    ├── extract_review_information.py  # Parses a review`<ul>` into structured Python dicts
    ├── save_reviews.py                # Writes scraped reviews to a timestamped CSV file
    ├── select_chromedriver.py         # Picks the correct ChromeDriver for your OS/CPU
    ├── chromedrivers/                 # ChromeDriver binaries
    ├── data/                          # Output folder for CSVs (created automatically)
    ├── old_files/              	     # Contains older failed versions of code and project tasks
    ├── requirements_short.txt         # Minimal package list
    ├── requirements_conda.txt         # Full conda environment file
    ├── requirements_pip.txt           # Full pip requirements for virtualenv/pip
    └── README.md                      # This file

## Requirements

**System:**

- Google Chrome installed.
- ChromeDriver matching your Chrome version (binaries are bundled within this repository and are placed in the `chromedrivers/` folder).
- Python 3.10+ installed (or the version provided by your conda environment).
- Either:
  - miniconda / miniforge (recommended), or
  - Python + venv + pip.

**Core Python packages:**

- `selenium`
- `beautifulsoup4`
- `requests`
- `jupyter` (optional but useful for analysis)

The full dependency lists are in:

- `requirements_short.txt` — minimal
- `requirements_conda.txt` — conda environment
- `requirements_pip.txt` — pip requirements

## Installation

### Option A – Using conda (recommended)

1. Install miniconda or miniforge from their official website.
2. Open an Anaconda Prompt / terminal in the project folder.
3. Create and activate an environment.

Minimal environment (smallest set of packages):

    conda create -n yelp-scraper -c conda-forge python=3.14
    conda activate yelp-scraper
    conda install -c conda-forge --file requirements_short.txt

Full environment (many extra tools, including Jupyter, etc.):

    conda env create -n yelp-scraper -c conda-forge -f requirements_conda.txt
    conda activate yelp-scraper

### Option B – Using pip

1. Open a terminal in the project folder.
2. Create and activate a virtual environment:

   python -m venv .venv

On macOS / Linux activate via:

    source .venv/bin/activate

On Windows activate via:

    .venv\Scripts\activate

3. Install packages:

   pip install -r requirements_pip.txt

## ChromeDriver setup

`select_chromedriver.py` expects the following folder structure (relative to the project root):

    chromedrivers/
      ├── win32/chromedriver.exe
      ├── win64/chromedriver.exe
      ├── mac-x64/chromedriver
      ├── mac-arm64/chromedriver
      └── linux64/chromedriver

  The script automatically selects the appropriate Chromedriver depending on the operating system used.

## Configuring what to scrape

Open `main.py` and adjust the URL and number of pages:

    url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"
    # url = "https://www.yelp.com/biz/g%C3%A4rtnerplatz-alm-m%C3%BCnchen"

    review_information = scrape.scrape_yelp(url, 5)  # 5 = number of review pages

- Replace `url` with the Yelp business page you want to scrape.
- Change the second argument (`5` in the example) to control how many review pages are scraped:
  - `1` → only the first page of reviews
  - `5` → first five pages of reviews
  - `0` (default) → scrape until there is no “next” button

## Running the scraper

With your environment activated and `main.py` configured, run:

    python main.py

What happens:

- A Chrome window opens and automatically walks through the review pages.
- After scraping, a CSV file like `data/reviews_20251119-153045.csv` is created.
- Each row in the CSV corresponds to one review, with columns:

  - `username`
  - `location`
  - `date`
  - `rating`
  - `review_text`

You can then open this CSV in pandas, Excel, or any other analysis tool.

## Ethical and practical scraping notes

- Respect Yelp’s Terms of Service; use this project only for educational or personal purposes.
- Do not scrape huge numbers of pages in one go:
  - The script already waits between page loads to be polite.
  - You can further limit scraping by reducing `max_pages`.
- The HTML structure on Yelp can change at any time.If the scraper stops working, you may need to update CSS selectors in:
  - `scrape_yelp.py`
  - `extract_review_information.py`

## Ideas for further work

These ideas align well with typical project requirements:

- **Scraping extensions**

  - Generalise the script to handle multiple businesses.
  - Read the review website URL/s from from a text file instead of providing it in main.py
  - Extract the number of reviews per page (default is 10 for yelp and is currently hardcoded)
  - Extend the scraper to other platforms (TripAdvisor, Google Maps, etc.).
    - This can be done by creating different scrape_X.py files where X would be the platform name.
    - By reading the provided URL, the program can identify which platform it is and accordingly execute the associated scrape file.

- **Data analysis**

  - Load the CSV into pandas.
  - Explore rating distributions, review lengths, or word frequencies.
  - Plot rating trends over time.
- **Natural language processing**

  - Perform basic sentiment analysis on review text.
  - Extract common positive and negative phrases.
- **Modelling and prediction**

  - Train a simple model that predicts star ratings from review text.
  - Cluster reviews to discover themes (service, food, atmosphere, etc.).

This project gives you a clean, end‑to‑end pipeline: from raw web data on Yelp to a structured dataset that is ready for analysis or machine learning.
