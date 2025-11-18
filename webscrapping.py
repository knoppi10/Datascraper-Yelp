from bs4 import BeautifulSoup
import requests
import time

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
#             our project tasks            #
# **************************************** #

# 1. Demonstrate practical web scraping skills by collecting real-
#    world data from Yelp, focusing on one restaurant with a large
#    number of reviews.

# 2. Retrieve and organize key information, including review text, 
#    rating, and date, and store the data in a structured format
#    (e.g., CSV or JSON).

# 3. Showcase your project implementation with well-organized code 
#    and project structure on GitHub, including: - README.md
#    describing the project goals and methods - requirements.txt 
#    listing necessary libraries - clear file management and
#    modularized code organization

# 4. Present your code and scraping logic during the exhibition — 
#    explaining your approach (e.g., using requests, BeautifulSoup,
#    or Selenium) and demonstrating how data was collected 
#    efficiently and ethically.

# 5. Reflect on the challenges you faced during the project (e.g., 
#    website structure changes, pagination, anti-scraping mechanisms)
#    and how you addressed them.

# 6. Discuss potential next steps after obtaining the data — for example: 
#    - how you could analyze or visualize customer sentiment and rating 
#      trends,
#    - how you might extend the scraper to other platforms (e.g., 
#      TripAdvisor, Google Maps), 
#    - or how you could build predictive models (e.g., predicting 
#      ratings from text reviews).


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
header = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36"
}

# why using headers?
# because most websites block requests which have no
# valid user agent
# here we will use the chrome header. it says that we are
# running a chrome browser with version 107.0.0.0 on a
# windows 10 64bit machine

# URL from our target website
url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"

response = requests.get(url, headers = header, timeout=(2, 10))
response.raise_for_status()

# first we give the blank html text to beautiful soup
# second we specify the html parser to avoid warnings
# you can use any other parser you know
# the html.parser is build in with python
soup = BeautifulSoup(response.text, "html.parser")

# if you want to look into the HTML code
# print(soup.prettify())

# title of the restaurant from yelp
# soup.find_all("h1") # --> for testing
title = soup.find("h1").text

# date, name, rating, added photos, review text
soup.find_all("ul", class_ = "list__09f24__ynIEd")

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

chrome_options = Options()

# hides info that browser is controlled automatically
chrome_options.add_argument("--disable-blink-features=AutomationControlled")

chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
chrome_options.add_argument("--headless=new")
chrome_options.add_argument("--disable-extensions")

chrome_service = Service(executable_path = r"C:\Daten\chromedriver.exe")

driver = webdriver.Chrome(service=chrome_service, options=chrome_options)

url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"

driver.get(url)

# driver.title
time.sleep(5)
html = driver.page_source

# try:
#     element = WebDriverWait(driver, 10).until(
#         EC.presence_of_element_located((By.CSS_SELECTOR, "ul.list__09f24__ynIEd"))
#     )
# except Exception as e:
#     print(f"Error: {e}")

driver.quit()