# old stuff, can be removed before final publishing

# from bs4 import BeautifulSoup
# import requests
# import time

# only the test example from Yanfei
# url = "https://docs.dnb.com/partner/en-US/iso_country_codes"

# requests.get(url, timeout=(2,3))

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

# you have to install the following programms:
#    - miniconda/miniforge
#    - chrome webbrowser

# maybe you have to register conda for your system via the miniconda
# promt or via the miniforge promt and then run the following command:
#    conda init

# then create a new conda environment from the requirements.txt:
#    conda create --name NAMEOFYOURENV --channel conda-forge --file requirements.txt

import time
from datetime import datetime

import platform
import struct

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from bs4 import BeautifulSoup

import csv



# this function extract all information we want from the reviews
# the HTML (e.g. a, div, li, ul) and CSS (e.g. y-css-1x1e1r2) tags
# can be found in the build in code inspector in your browser
# in firefox and chrome press F12 to open the dev tools
def extract_review_information(reviews):
    results = []
    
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
            results.append(review_data)
    
    return results


# selenium requires an additional programm to automate your chrome browser
# this function select hopefully the right version for you since the
# build-in function within selenium didnt work
def select_chromedriver() -> str:
    os_name = platform.system().lower()
    machine_type = platform.machine().lower()

    # Windows
    if os_name == "windows":
        if struct.calcsize("P") * 8 == 64:  # 64-bit
            return r"chromedrivers/win64/chromedriver.exe"
        else:  # 32-bit
            return r"chromedrivers/win32/chromedriver.exe"

    # macOS
    elif os_name == "darwin":
        if machine_type == "arm64" or machine_type == "aarch64":  # Apple Silicon (M1/M2)
            return r"chromedrivers/mac-arm64/chromedriver"
        else:  # Intel Mac
            return r"chromedrivers/mac-x64/chromedriver"

    # Linux
    elif os_name == "linux":
        if machine_type == "x86_64" or machine_type == "amd64":  # 64-bit
            return r"chromedrivers/linux64/chromedriver"
        else:  # 32-bit
            return r"none"

    # unknown os
    else:
        return "none"

# simple save the given dictionary to the file called reviews.csv
# with the build in csv package
def save_reviews(review_information):
    timestamp = datetime.now()
    timestamp = timestamp.strftime("%Y%m%d-%H%M%S")
    csv_name = f"data/reviews_{timestamp}.csv"

    with open(csv_name, mode="w", newline="", encoding="utf-8") as file:
        # head columns
        fieldnames = ["username", "location", "date", "rating", "review_text"]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(review_information)


# our main scraping logic
def scrape_yelp(basic_url: str, max_pages: int = 0):
    review_information = []

    # set some options for our chrome webbrowser
    chrome_options = Options()
    # hides info that browser is controlled automatically
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    # start chrome in the background so that we cannot see anything
    # this option saves ressources but doesnt work for our project
    # chrome_options.add_argument("--headless=new")
    # start chrome with a gui (graphical user interface) like you will do it
    # every day
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-extensions")
    chromedriver_path = select_chromedriver()
    chrome_service = Service(executable_path = chromedriver_path)

    # start chrome
    driver = webdriver.Chrome(service=chrome_service, options=chrome_options)


    # pagination logic via loop

    page_count = 0
    next_side = True
    while next_side:
        # for ethical scraping
        start_time = time.time()

        # exit while loop if the given page count is reached
        if (page_count != 0) & (page_count == max_pages):
            break
        
        start = page_count * 10

        # change the url, open it and save all html code to a variable
        url = f"{basic_url}?start={start}"
        driver.get(url)
        # wait for the content to be loaded
        # time.sleep(5)
        # wait for the navigation bar at the bottom of the reviews
        try:
            element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((
                    By.CSS_SELECTOR, 'div.navigation-button-container__09f24__SvcBh'
                ))
            )
        except Exception as e:
            # print(f"Following error occurred: {e}")
            print(f"Cannot find the navigation bar at the bottom of the reviews")
            print(f"Stop scraping after review page {page_count+1}")
            next_side = False


        html = driver.page_source

        # bring the html code into the beautiful soup format
        soup = BeautifulSoup(html, "html.parser")

        # check if there is a clickable next page button
        next_button = soup.find_all("a", class_="next-link")

        # stop the loop after this iteration if there is no next page button
        if next_button == None:
            next_side = False

        # extract the reviews information which are in the 8. ul
        # [7] because python starts counting by 0
        reviews = soup.find_all("ul", class_ = "list__09f24__ynIEd")[7]

        # call the extract function from above
        results = extract_review_information(reviews)

        # since the results are in a dictionary we have to add every
        # single line to our "master" dictionary 
        for result in results:
            review_information.append(result)

        end_time = time.time()
        # check if we finished too quickly and slow down our srcipt
        # avoids blocking (e.g. false-positive DDOS detection) or
        # crashing the server because it cannot handle that much requests
        execution_time = end_time - start_time
        if execution_time < 3:
            time.sleep(3)
        
        variables = ["start_time", "end_time", "execution_time", "element"]
        for var in variables:
            if var in locals():
                del locals()[var]
            elif var in globals():
                del globals()[var]

        page_count += 1
    
    # close the browser after successfully extracting all needed data
    driver.quit()

    # call the save function from above
    save_reviews(review_information)

    

# this is the main entry point for the programm
if __name__ == "__main__":
    # our website with the reviews we want to scrape
    # url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"
    url = "https://www.yelp.com/biz/g%C3%A4rtnerplatz-alm-m%C3%BCnchen"

    # call the scrape function from above
    # you have to specify the url and "how many" reviews you want to scrape
    # here 5 so we scrape the first 50 reviews
    scrape_yelp(url, 5)

    # TODO: use pandas instead of dictionarys to improve code performance
    #       for large numbers of reviews

    # TODO: README

    # also some old stuff
    # title of the restaurant from yelp
    # soup.find_all("h1") # --> for testing
    # title = soup.find("h1").text
