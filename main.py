import src.scrape_yelp as scrape
import src.save_reviews as save


if __name__ == "__main__":
    # website link with reviews to scrape
    url = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"
    #url = "https://www.yelp.com/biz/g%C3%A4rtnerplatz-alm-m%C3%BCnchen"

    # scrapes a website with reviews given the website url and "how many" reviews to scrape
    review_information = scrape.scrape_yelp(url, 5)
    
    # Exports the scraped review information to a csv file
    save.save_reviews(review_information)
