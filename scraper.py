from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random

# Configure Chrome to be less detectable
chrome_options = Options()
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_argument("--disable-extensions")
chrome_options.add_argument("--no-first-run")
chrome_options.add_argument("--disable-default-apps")
chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# Exclude the collection of enable-automation switches
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

def random_delay(min_time=0.1, max_time=4.0):
    time.sleep(random.uniform(min_time, max_time))

# Initialize the Chrome driver
driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=chrome_options
)

# Execute script to hide webdriver property
driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
    'source': '''
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        })
    '''
})
def amazon_scraper():
    try:
        print("Opening Amazon Turkey...")
        driver.get("https://www.amazon.com.tr")

        random_delay(2,4)

        print("Waiting for searching bar...")
        search_bar_amazon = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "twotabsearchtextbox"))
        )

        search_bar_amazon.click()
        random_delay(0.5, 2)

        print("Typing search query...")
        search_text = "iphone 15"
        for i in search_text:
            time.sleep(random.uniform(0.05, 0.2))
            search_bar_amazon.send_keys(i)

        random_delay(0.5, 1)

        print("Clicking search button...")
        search_button_amazon = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "nav-search-submit-button"))
        )
        search_button_amazon.click()

        # Wait for results to load
        print("Waiting for search results...")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "[data-component-type='s-search-result']"))
        )

        random_delay(2, 3)

        # Find products
        print("Extracting product data...")

        products = driver.find_elements(By.CSS_SELECTOR, "[data-component-type='s-search-result']")

        product_list = []

        for idx, product in enumerate(products[4:12], 1):  # Get first 10 products
            try:
                # Extract title - FIXED: Try multiple selectors
                title = "N/A"
                try:
                    # Try primary selector
                    title_element = product.find_element(By.CSS_SELECTOR, "h2.a-size-mini span.a-size-medium")
                    title = title_element.text
                except:
                    try:
                        # Alternative selector
                        title_element = product.find_element(By.CSS_SELECTOR, "h2 span")
                        title = title_element.text
                    except:
                        try:
                            # Last resort - any h2 text
                            title_element = product.find_element(By.CSS_SELECTOR, "h2")
                            title = title_element.text
                        except:
                            title = "N/A"

                # Extract price
                try:
                    price_whole = product.find_element(By.CLASS_NAME, "a-price-whole").text
                    price_fraction = product.find_element(By.CLASS_NAME, "a-price-fraction").text
                    price = f"{price_whole}{price_fraction}"
                except:
                    try:
                        price_whole = product.find_element(By.CSS_SELECTOR, "span .a-spacing-top-mini .a-color-base").text
                        price = f"{price_whole}"
                        price = price[:-3]
                        price = price[:-3] + price[-2:]
                    except:
                        price = "N/A"

                # Extract rating
                try:
                    rating_element = product.find_element(By.CSS_SELECTOR, "span.a-icon-alt")
                    rating = rating_element.get_attribute("innerHTML")
                except:
                    rating = "N/A"

                # Extract review count - FIXED: Better selector
                review_count = "0"
                try:
                    # Try to find review count with aria-label
                    review_element = product.find_element(By.CSS_SELECTOR, "[aria-label$='derecelendirme']")
                    review_count = review_element.get_attribute("aria-label").split()[0]
                except:
                    try:
                        # Alternative: look for the number after rating
                        review_element = product.find_element(By.CSS_SELECTOR, "span.a-size-base")
                        review_text = review_element.text
                        if review_text and review_text.replace('.', '').replace(',', '').isdigit():
                            review_count = review_text
                    except:
                        try:
                            review_element = product.find_element(By.CSS_SELECTOR, "span .puis-normal-weight-text")
                            review_count = review_element.text

                        except:
                            try:
                                review_element = product.find_element(By.CLASS_NAME, "puis-normal-weight-text")
                                review_count = review_element.text
                            except:
                                review_count = "0"

                # Extract product link - FIXED: Get the correct h2 link
                link = "N/A"
                try:
                    # Primary selector: h2 link
                    link_element = product.find_element(By.CSS_SELECTOR, "[data-component-type='s-product-image'] a")
                    link = link_element.get_attribute("href")
                except:
                    try:
                        # Fallback: more specific
                        link_element = product.find_element(By.CSS_SELECTOR, "h2.a-size-mini a")
                        link = link_element.get_attribute("href")
                    except:
                        try:
                            # Last resort: any link with /dp/ in href (product links have this)
                            link_element = product.find_element(By.CSS_SELECTOR, "a[href*='/dp/']")
                            link = link_element.get_attribute("href")
                        except:
                            try:
                                link_element = product.find_element(By.CSS_SELECTOR, "[data-cy='secondary-offer-recipe']")
                                link = link_element.get_attribute("href")

                            except:
                                link = "N/A"

                if price != "N/A":
                    formatted_price = str(price)
                    formatted_price = formatted_price[:-2] + "," + formatted_price[-2:]
                else:
                    formatted_price = "N/A"
                product_data = {
                    'title': title,
                    'price': formatted_price,
                    'rating': rating,
                    'reviews': review_count,
                    'link': link
                }


                product_list.append(product_data)
                print(f"{idx}. {title} - {formatted_price} TL")

            except Exception as e:
                print(f"Error extracting product {idx}: {e}")
                continue

        print(f"\nTotal products scraped: {len(product_list)}")

        # Print all products
        print("\n=== Product Details ===")
        for i, prod in enumerate(product_list, 1):
            print(f"\nProduct {i}:")
            print(f"  Title: {prod['title']}")
            print(f"  Price: {prod['price']}")
            print(f"  Rating: {prod['rating']}")
            print(f"  Reviews: {prod['reviews']}")
            print(f"  Link: {prod['link'][:80] if prod['link'] != 'N/A' else 'N/A'}...")

        import csv

        with open('amazon_iphone_data.csv', 'w', newline='', encoding='utf-8') as f:
            if product_list:
                writer = csv.DictWriter(f, fieldnames=product_list[0].keys())
                writer.writeheader()
                writer.writerows(product_list)
        print("\nData saved to amazon_iphone_data.csv")

        # Keep browser open for 5 seconds so you can see the results
        print("\nKeeping browser open for 5 seconds...")
        time.sleep(5)

    except Exception as e:
        print(f"An error occurred: {e}")
        # Take a screenshot for debugging
        driver.save_screenshot("error_screenshot.png")
        print("Screenshot saved as error_screenshot.png")

    finally:
        driver.quit()
        print("Browser closed")



amazon_scraper()
