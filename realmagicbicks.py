import time
import os
import pandas as pd
import json
from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# make data folder if not done....
if not os.path.exists("data"):
    os.makedirs("data")

# Chrome options
options = Options()
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
)

driver = webdriver.Chrome(options=options)

# Magicbricks URL
url = "https://www.magicbricks.com/property-for-sale/residential-real-estate?bedroom=2,3&proptype=Multistorey-Apartment,Builder-Floor-Apartment,Penthouse,Studio-Apartment,Residential-House,Villa&cityName=Mumbai-Metropolitan-Region&BudgetMin=80-Lacs"
driver.get(url)
# Scroll loop
all_data = []

for i in range(10):
    print(f"\n🔄 Scraping Page {i}...")
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
     

# wait for page to load
    time.sleep(5)

# Wait for cards to load
wait = WebDriverWait(driver, 10)
cards = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "mb-srp__card")))
print(f"✅ Found {len(cards)} cards")

# Data list
 

for card in cards:
    data = {}
    try:
        data["Title"] = card.find_element(By.CLASS_NAME, "mb-srp__card--title").text
    except:
        data["Title"] = "N/A"

    try:
        data["Price"] = card.find_element(By.CLASS_NAME, "mb-srp__card__price--amount").text
    except:
        data["Price"] = "N/A"

    try:
        data["Area"] = card.find_element(By.CLASS_NAME, "mb-srp__card__summary--value").text
    except:
        data["Area"] = "N/A"
        
    try:
        img_tag = card.find_element(By.TAG_NAME, "img")
        img_link = img_tag.get_attribute("src")

        if img_link.startswith("data:image"):
         img_link = img_tag.get_attribute("data-src") 
         
         #BASE64 CHECK
         if img_link.startswith("data:image"):
          img_link = "N/A"


        data["Image"] = img_link

    except:
         data["Image"] = "N/A"
           
         
    try:
    # Step 1: Find the <script type="application/ld+json"> tag
        script_tag = card.find_element(By.XPATH, './/script[@type="application/ld+json"]')
        json_data = json.loads(script_tag.get_attribute("innerHTML"))

    # Step 2: Extract the 'url' field from JSON
        href = json_data.get("url", "")
        #print("FOUND LINK:", href)

    # Step 3: Save in data dict
        data["link"] = href 
        
    except Exception as e:
        print("Error extracting link:", e)
        data["link"] = "N/A"
        
    all_data.append(data)

# Save to CSV with correct encoding
df = pd.DataFrame(all_data)
df.to_csv("magicbricks_data.csv", index=False, encoding="utf-8-sig")

print("Data saved to data/magicbricks_data.csv ✅ ")

time.sleep(20)
driver.quit()
 