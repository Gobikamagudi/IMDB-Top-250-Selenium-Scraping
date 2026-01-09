from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
from datetime import datetime
import time

# -----------------------
# Chrome Options 
# -----------------------
options = Options()
#options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

# VERY IMPORTANT (IMDb bot detection bypass)
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# ----------------------------
# Start Driver
# ----------------------------
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 30)

# ----------------------------
# Open IMDb Top 250
# ----------------------------
driver.get("https://www.imdb.com/chart/top/")
time.sleep(5)

driver.save_screenshot("imdb_headless_test.png")

# ✅ Wait for parent container first (IMPORTANT)
wait.until(
    EC.presence_of_element_located(
        (By.XPATH, "//ul[contains(@class,'ipc-metadata-list')]")
    )
)

movies = driver.find_elements(
    By.XPATH, "//li[contains(@class,'ipc-metadata-list-summary-item')]"
)

print("Movies found:", len(movies))

# ----------------------------
# Scraping
# ----------------------------
data = []
scraped_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

sno = 1

for movie in movies:
    if sno > 250:
        break

    try:
        title = movie.find_element(By.XPATH, ".//h3").text
        title = title.replace(f"{sno}.", "").strip()

        year = movie.find_elements(
            By.XPATH, ".//span[contains(@class,'cli-title-metadata-item')]"
        )[0].text

        rating = movie.find_element(
            By.XPATH, ".//span[contains(@aria-label,'IMDb rating')]"
        ).text

        data.append({
            "S.No": sno,
            "Title": title,
            "Release Year": year,
            "IMDb Rating": rating,
            "Scraped Time": scraped_time
        })

        sno += 1

    except Exception:
        print("Skipped one movie")

driver.quit()

# ----------------------------
# Save CSV
# ----------------------------
df = pd.DataFrame(data)
df.to_csv("imdb_top_250.csv", index=False)

print("✅ IMDb Top 250 scraped successfully")
print("🎬 Total movies scraped:", len(df))
