from bs4 import BeautifulSoup
import requests
import time

#only the test example from Yanfei
url = "https://docs.dnb.com/partner/en-US/iso_country_codes"

requests.get(url, timeout=(2,3))

response = requests.get(url)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html")

print(soup.prettify())

soup.find("div")
soup.find_all("div")

soup.find("table")
soup.find("div", _class="table_") # use class_ instead!

soup.find()