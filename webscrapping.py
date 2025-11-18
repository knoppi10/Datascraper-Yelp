# from bs4 import BeautifulSoup
# import requests
# import time

# only the test example from Yanfei
# url = "https://docs.dnb.com/partner/en-US/iso_country_codes"

# requests.get(url)

# response = requests.get(url)
# response.raise_for_status()

# soup = BeautifulSoup(response.text, "html")

# print(soup.prettify())

# soup.find("div")
# soup.find_all("div")

# soup.find("table")
# soup.find("div", _class="table_") # use class_ instead!

# soup.find()

# **************************************** #
#              our own project             #
# **************************************** #

# using this tutorial:
# https://brightdata.de/blog/wie/web-scraping-with-python

# Firefox header
# header = {
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:144.0) Gecko/20100101 Firefox/144.0"
# }

# Chrome header
# header = {
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36"
# }

# why using headers?
# because most websites block requests which have no
# valid user agent
# here we will use the chrome header. it says that we are
# running a chrome browser with version 107.0.0.0 on a
# windows 10 64bit machine

# URL from our target website
# url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"

# response = requests.get(url, headers = header, timeout=(2, 10))
# response.raise_for_status()

# first we give the blank html text to beautiful soup
# second we specify the html parser to avoid warnings
# you can use any other parser you know
# the html.parser is build in with python
# soup = BeautifulSoup(response.text, "html.parser")

# if you want to look into the HTML code
# print(soup.prettify())

# title of the restaurant from yelp
# soup.find_all("h1") # --> for testing
# title = soup.find("h1").text

# date, name, rating, added photos, review text
# soup.find_all("ul", class_ = "list__09f24__ynIEd")

# save it as a json or csv





# **************************************** #
#               with selenium              #
# **************************************** #

# after some troubles we switched to selenium
# https://www.scrapingbee.com/blog/selenium-python/

# https://googlechromelabs.github.io/chrome-for-testing/#stable

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from bs4 import BeautifulSoup
import platform

chrome_options = Options()

# hides info that browser is controlled automatically
chrome_options.add_argument("--disable-blink-features=AutomationControlled")

chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
#chrome_options.add_argument("--headless=new")
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--disable-extensions")

# select the right path
os_name = platform.system().lower()
if os_name == "windows":
    chromedriver_path = r"chromedrivers/chromedriver.exe"
elif os_name == "darwin":  # macOS
    chromedriver_path = r"chromedrivers/chromedriver"
else:  # Linux or other
    chromedriver_path = "none"
chrome_service = Service(executable_path = chromedriver_path)

driver = webdriver.Chrome(service=chrome_service, options=chrome_options)

url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"

driver.get(url)

# driver.title
# time.sleep(5)
html = driver.page_source

driver.quit()

soup = BeautifulSoup(html, "html.parser")

# title of the restaurant from yelp
# soup.find_all("h1") # --> for testing
title = soup.find("h1").text

# date, name, rating, added photos, review text
reviews = soup.find_all("ul", class_ = "list__09f24__ynIEd")[7]

review_information = []

for review in reviews.find_all("li"):
    # username
    username_element = review.select_one('a.y-css-1x1e1r2')
    username = username_element.text if username_element else "unknown"

    # location
    location_element = review.find("div", {"data-testid": "UserPassportInfoTextContainer"})
    location = location_element.text if location_element else "unknown"

    # date
    date_element = review.select_one('span.y-css-1vi7y4e')
    date = date_element.text if date_element else "unknown"

    # rating
    rating_element = review.select_one('div[aria-label*="star rating"]')
    rating = rating_element.get("aria-label", "unknown").split()[0] if rating_element else "unknown"

    # review text
    review_text_element = review.select_one('p.comment__09f24__D0cxf span.raw__09f24__T4Ezm')
    review_text = review_text_element.text if review_text_element else "unknown"

    if username != "unknown":
        review_data = {
            "username": username,
            "location": location,
            "date": date,
            "rating": rating,
            "review_text": review_text
        }
        review_information.append(review_data)


# save it as a json or csv
