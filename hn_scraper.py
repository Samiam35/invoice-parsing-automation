# hn_scraper.py

import requests
from bs4 import BeautifulSoup

# Step 1: Fetch the Hacker News homepage
url = "https://news.ycombinator.com/"
response = requests.get(url)

# Step 2: Parse the HTML
soup = BeautifulSoup(response.text, "html.parser")

# Step 3: Select all article links using CSS selector
titles = soup.select(".titleline a")

# Step 4: Print each title
print("\n📰 Hacker News Top Articles:\n")
for i, title in enumerate(titles, 1):
    print(f"{i}. {title.text}")
input("Press enter to exit...")