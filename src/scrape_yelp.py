import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import src.extract_review_information as extract
import src.select_chromedriver as driv

import random
# import secrets
# secrets can also be used to generate random numbers
# its more advanced and often used for security reasons like
# generating passwords, session ids, tokens etc.
# it generates truly unpredictable random numbers

# main scraping logic
def scrape_yelp(basic_url: str, max_pages: int = 0):
    """
    Scrape Yelp reviews from a single business page.

    Parameters
    ----------
    basic_url : str
        Yelp business URL without pagination (no ?start=... at the end).
    max_pages : int, optional
        Maximum number of review pages to scrape.
        If 0 (default), scrape until there is no "next" page.

    Returns
    -------
    list[dict]
        List of review dictionaries.
    """
    review_information = []

    # set  options for  chrome webbrowser
    chrome_options = Options()
   
    # hides info that browser is controlled automatically
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # start chrome in the background so that we cannot see anything
    # this option saves ressources but doesnt work for our project
    # chrome_options.add_argument("--headless=new")

    # Start chrome with a gui (graphical user interface)
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-extensions")
    
    chromedriver_path = driv.select_chromedriver()
    if chromedriver_path == "none":
        raise RuntimeError(
            "Could not determine the correct ChromeDriver for this system. "
            "Please check your 'chromedrivers' folder and operating system."
        )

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
        
        start = page_count * 10 # 10 reviews per page on yelp

        # change the url, open it and save all html code to a variable
        url = f"{basic_url}?start={start}"
        driver.get(url)
        
        # wait for the navigation bar at the bottom of the reviews
        try:
            element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((
                    By.CSS_SELECTOR, 'div.navigation-button-container__09f24__SvcBh'
                ))
            )
        except Exception as e:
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
        # if not found exit the loop
        try:
            reviews = soup.find_all("ul", class_ = "list__09f24__ynIEd")[7] # [7] because python starts counting by 0
        except Exception as e:
            print(f"Cannot find yelp reviews")
            print(f"Stop scraping with {page_count+1} pages correctly scraped")
            break

        # call the extract function from above
        results = extract.extract_review_information(reviews)

        # since the results are in a dictionary we have to add every
        # single line to our "master" dictionary 
        for result in results:
            review_information.append(result)

        end_time = time.time()
        
        # check if we finished too quickly and slow down our srcipt
        # avoids blocking (e.g. false-positive DDOS detection) or
        # crashing the server because it cannot handle that much requests
        execution_time = end_time - start_time
        if execution_time < 4:
            time.sleep(random.randint(4, 10))
        
        variables = ["start_time", "end_time", "execution_time", "element"]
        for var in variables:
            if var in locals():
                del locals()[var]
            elif var in globals():
                del globals()[var]

        page_count += 1
    
    # close the browser after successfully extracting all needed data
    driver.quit()

    return review_information

