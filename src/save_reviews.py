import csv
from datetime import datetime
import os

def save_reviews(review_information):
    """
    Save a list of review dictionaries to a CSV file.

    Parameters
    ----------
    review_information : iterable[dict]
        Iterable of dictionaries with the keys:
        'username', 'location', 'date', 'rating', 'review_text'.
    output_dir : str, optional
        Directory where the CSV file will be stored. Defaults to "data".

    Returns
    -------
    str
        Path to the created CSV file as a string.
    """


    if not os.path.exists("scraped_data"):
        os.mkdir("scraped_data")

    timestamp = datetime.now()
    timestamp = timestamp.strftime("%Y%m%d-%H%M%S")
    csv_name = f"scraped_data/reviews_{timestamp}.csv"

    with open(csv_name, mode="w", newline="", encoding="utf-8") as file:
        # head columns
        fieldnames = ["username", "location", "date", "rating", "review_text"]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(review_information)
