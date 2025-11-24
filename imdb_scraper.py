from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# ------------ Setup ------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

url = "https://www.imdb.com/chart/top/"
driver.get(url)

time.sleep(3)

# ------------ Scroll to load all movies ------------
last_height = driver.execute_script("return document.body.scrollHeight")

while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height

time.sleep(2)

# ------------ Scrape movies ------------
movies = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")
print(f"Movies Found: {len(movies)}")

movie_data = []

for index, movie in enumerate(movies, start=1):
    try:
        raw_title = movie.find_element(By.CSS_SELECTOR, "h3.ipc-title__text").text

        # Split rank from movie name
        rank, title = raw_title.split(".", 1)
        title = title.strip()  # remove extra spaces

        year = movie.find_element(By.CSS_SELECTOR, "span.cli-title-metadata-item").text
        rating = movie.find_element(By.CSS_SELECTOR, ".ipc-rating-star--rating").text

        movie_data.append([rank, title, year, rating])

    except:
        continue

driver.quit()

# ------------ Save CSV ------------
df = pd.DataFrame(movie_data, columns=["Rank", "Title", "Year", "IMDb Rating"])
df.to_csv("imdb_top_250.csv", index=False)

print("\nScraping Completed!")
print(f"Saved {len(movie_data)} movies to imdb_top_250.csv")
