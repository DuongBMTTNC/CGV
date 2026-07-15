from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

import pandas as pd
import time
import re

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install())
)

driver.get("https://www.cgv.vn/default/cinox/site")

wait = WebDriverWait(driver, 10)

cities = driver.find_elements(By.CSS_SELECTOR,
                              "div.cinemas-area span[id^='cgv_city_']")

city_data = []
cinema_data = []

for city in cities:

    city_id = city.get_attribute("id").replace("cgv_city_", "")
    city_name = city.text.strip()

    # click khu vực
    driver.execute_script("arguments[0].click();", city)

    time.sleep(1)

    city_data.append({
        "city_id": city_id,
        "city_name": city_name
    })

    # các rạp đang hiện sau khi click
    cinemas = driver.find_elements(
        By.CSS_SELECTOR,
        f"div.cinemas-list li.cgv_city_{city_id}"
    )

    for cinema in cinemas:

        span = cinema.find_element(By.TAG_NAME, "span")

        cinema_id = span.get_attribute("id").replace("cgv_site_", "")
        cinema_name = span.text.strip()

        onclick = span.get_attribute("onclick")

        m = re.search(r"site\('(.*?)'", onclick)
        cinema_url = m.group(1) if m else ""

        cinema_data.append({
            "cinema_id": cinema_id,
            "cinema_name": cinema_name,
            "city_id": city_id,
            "city_name": city_name,
            "cinema_url": cinema_url
        })

driver.quit()

pd.DataFrame(city_data).to_csv(
    "city.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(cinema_data).to_csv(
    "cinema.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Done!")