# This function extracts all information we want from the reviews.
# The HTML (e.g. a, div, li, ul) and CSS (e.g. y-css-1x1e1r2) tags
# can be found in the code inspector in your browser.
# In Firefox and Chrome press F12 to open the dev tools.

def extract_review_information(reviews):
    """
    Extract review information from a <ul> of Yelp reviews.

    Parameters
    ----------
    reviews : bs4.element.Tag
        The <ul> element that contains all review <li> elements.

    Returns
    -------
    list[dict]
        List of dictionaries with keys:
        'username', 'location', 'date', 'rating', 'review_text'.
    """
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
