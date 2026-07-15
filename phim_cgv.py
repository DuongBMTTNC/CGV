from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

import pandas as pd
import time

# ==============================
# Khởi tạo Selenium
# ==============================

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

url = "https://www.cgv.vn/default/movies/coming-soon-1.html"
driver.get(url)

time.sleep(5)

# ==============================
# Lấy HTML
# ==============================

soup = BeautifulSoup(driver.page_source, "html.parser")
driver.quit()

# ==============================
# Khởi tạo dữ liệu
# ==============================

movies = []
genres = set()
movie_genres = []

movie_id = 1

items = soup.select("li.film-lists")

# ==============================
# Crawl dữ liệu
# ==============================

for item in items:

    # Tên phim
    movie_name = item.select_one("h2.product-name a").get_text(strip=True)

    genre_text = ""
    duration = ""
    release_date = ""

    infos = item.select("div.cgv-movie-info")

    for info in infos:
        label = info.select_one(".cgv-info-bold").get_text(strip=True)
        value = info.select_one(".cgv-info-normal").get_text(" ", strip=True)

        if "Thể loại" in label:
            genre_text = value

        elif "Thời lượng" in label:
            duration = value

        elif "Khởi chiếu" in label:
            release_date = value

    # Thêm vào bảng movie
    movies.append({
        "movie_id": movie_id,
        "movie_name": movie_name,
        "duration": duration,
        "release_date": release_date
    })

    # Tách thể loại
    genre_list = [g.strip() for g in genre_text.split(",") if g.strip()]

    for genre in genre_list:

        # genre.csv
        genres.add(genre)

        # movie_genre.csv
        movie_genres.append({
            "movie_id": movie_id,
            "genre_name": genre
        })

    movie_id += 1

# ==============================
# DataFrame
# ==============================

movie_df = pd.DataFrame(movies)

genre_df = pd.DataFrame({
    "genre_name": sorted(genres)
})

movie_genre_df = pd.DataFrame(movie_genres)

# ==============================
# Xuất CSV
# ==============================

movie_df.to_csv(
    "movie.csv",
    index=False,
    encoding="utf-8-sig"
)

genre_df.to_csv(
    "genre.csv",
    index=False,
    encoding="utf-8-sig"
)

movie_genre_df.to_csv(
    "movie_genre.csv",
    index=False,
    encoding="utf-8-sig"
)

print("===== Movie =====")
print(movie_df.head())

print("\n===== Genre =====")
print(genre_df.head())

print("\n===== Movie_Genre =====")
print(movie_genre_df.head())

print("\nĐã lưu:")
print("- movie.csv")
print("- genre.csv")
print("- movie_genre.csv")