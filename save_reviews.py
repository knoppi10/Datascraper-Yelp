import csv
from datetime import datetime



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
