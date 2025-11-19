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


import scrape_yelp as scrape

# this is the main entry point for the programm
if __name__ == "__main__":
    # our website with the reviews we want to scrape
    url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"
    #url = "https://www.yelp.com/biz/g%C3%A4rtnerplatz-alm-m%C3%BCnchen"

    # call the scrape function from above
    # you have to specify the url and "how many" reviews you want to scrape
    # here 5 so we scrape the first 50 reviews
    scrape.scrape_yelp(url, 5)

    # TODO: use pandas instead of dictionarys to improve code performance
    #       for large numbers of reviews

    # TODO: README

    # also some old stuff
    # title of the restaurant from yelp
    # soup.find_all("h1") # --> for testing
    # title = soup.find("h1").text
