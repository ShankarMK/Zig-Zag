import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

# பிரவுசரைத் தயார் செய்தல்
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

try:
    # உதாரணமாக Mudah.my தளத்திற்குச் செல்லுதல்
    url = "https://www.mudah.my/penang/cars-for-sale"
    driver.get(url)
    print("தளம் வெற்றிகரமாகத் திறக்கப்பட்டது!")
    
    # தளம் லோட் ஆக 10 விநாடிகள் காத்திருக்கவும்
    time.sleep(10)

    print("தகவல்களைத் திரட்டுகிறேன்...")
    
    # கார் பெயர்கள் மற்றும் விலைகளைத் தேடுதல்
    titles = driver.find_elements("xpath", "//h2") # கார் பெயர்கள்
    prices = driver.find_elements("xpath", "//div[contains(text(), 'RM')]") # விலைகள்

    car_data = []

    # திரட்டிய தகவல்களைத் திரையில் காட்டுதல்
    for i in range(min(len(titles), len(prices))):
        car_name = titles[i].text
        car_price = prices[i].text
        print(f"கார்: {car_name} | விலை: {car_price}")
        car_data.append([car_name, car_price])

    # எக்செல் (CSV) கோப்பாகச் சேமித்தல்
    if car_data:
        with open('malaysia_cars.csv', 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Car Model", "Price"]) # தலைப்பு
            writer.writerows(car_data)
        print("வாழ்த்துகள் சக்கர்! டேட்டா 'malaysia_cars.csv' கோப்புல சேமிக்கப்பட்டுவிட்டது.")
    else:
        print("மன்னிக்கவும், தகவல்கள் எதுவும் கிடைக்கவில்லை. இணையதள அமைப்பைச் சரிபார்க்கவும்.")

except Exception as e:
    print("பிழை ஏற்பட்டுள்ளது:", e)

finally:
    # 5 விநாடிகளுக்குப் பிறகு பிரவுசரை மூடுதல்
    time.sleep(5)
    driver.quit()