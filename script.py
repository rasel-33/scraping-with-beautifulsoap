from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException, ElementClickInterceptedException
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import csv, time, html
from multiprocessing import Pool, cpu_count

BASE_URL = "https://www.windenergyhamburg.com"

options = webdriver.ChromeOptions()
# Comment out headless for manual interaction
# options.add_argument("--headless")
options.add_argument("--start-maximized")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")


def get_driver():
    return webdriver.Chrome(options=options)


def load_all_exhibitors():
    """Use Selenium to expand full exhibitor list, then collect links."""
    driver = get_driver()
    driver.get(f"{BASE_URL}/exhibit-visit/exhibitor-directory")
    time.sleep(2)

    print("⚠ Please manually accept cookies in the opened browser, then press Enter here to continue...")
    input("Press Enter after accepting cookies...")

    # Keep clicking "Load More"
    while True:
        try:
            load_more = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a.btn.btn--2.mb-e"))
            )
            current_count = len(driver.find_elements(By.CSS_SELECTOR, "li.hmc-platform-search-list__item"))
            driver.execute_script("arguments[0].click();", load_more)

            WebDriverWait(driver, 10).until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR, "li.hmc-platform-search-list__item")) > current_count
            )

            print(f"➡ Clicked Load More (currently {current_count} items)")
            time.sleep(1)

        except TimeoutException:
            print("✅ All exhibitors loaded")
            break
        except (StaleElementReferenceException, ElementClickInterceptedException):
            time.sleep(1)
            continue

    # Collect all exhibitor links
    list_items = driver.find_elements(By.CSS_SELECTOR, "li.hmc-platform-search-list__item")
    exhibitor_links = []
    for li in list_items:
        try:
            a_tag = li.find_element(By.CSS_SELECTOR, "h3 a")
            company_name = html.unescape(a_tag.get_attribute("innerHTML").strip())
            detail_link = urljoin(BASE_URL, a_tag.get_attribute("href"))
            exhibitor_links.append((company_name, detail_link))
        except:
            pass

    driver.quit()
    return exhibitor_links


def scrape_detail(args):
    """Scrape details from each exhibitor page using BeautifulSoup."""
    company_name, detail_link = args
    driver = get_driver()
    driver.get(detail_link)
    time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()

    website = email = ctype = location = address = phone = description = brands = None

    # Website + Email
    for a in soup.select("li.list-inline-item a"):
        href = a.get("href") or ""
        if href.startswith("http") and "windenergyhamburg.com" not in href:
            website = href.strip()
        if href.startswith("mailto:"):
            email = href.replace("mailto:", "").strip()

    # Type
    type_elems = soup.select("li.hmc-mr-md-l.hmc-mb-l.d-flex.d-md-inline-flex div")
    if type_elems:
        ctype = ", ".join([e.get_text(strip=True) for e in type_elems if e.get_text(strip=True)]) or None

    # Location
    loc_elem = soup.select_one("li span i.fas.fa-map-marker-alt")
    if loc_elem:
        location = loc_elem.find_parent("span").get_text(strip=True)

    # Address
    addr_elem = soup.select_one("li:has(label:-soup-contains('Address')) p")
    if addr_elem:
        address = " ".join(addr_elem.get_text(strip=True).splitlines())

    # Phone
    phone_elem = soup.select_one("li:has(label:-soup-contains('Phone'))")
    if phone_elem:
        phone = phone_elem.get_text(strip=True).replace("Phone", "").strip()

    # Description
    desc_elem = soup.select_one("p.text-1")
    if desc_elem:
        description = " ".join(desc_elem.get_text(" ", strip=True).split())

    # Brands
    brands_elem = soup.select("li:has(label:-soup-contains('Brands')) ul li span")
    if brands_elem:
        brands = ", ".join([b.get_text(strip=True) for b in brands_elem])

    return [company_name, website, email, ctype, location, address, phone, description, brands, detail_link]


if __name__ == "__main__":
    exhibitor_links = load_all_exhibitors()
    print(f"📌 Total exhibitors found: {len(exhibitor_links)}")

    # Multiprocessing
    with Pool(cpu_count()) as pool:
        results = pool.map(scrape_detail, exhibitor_links)

    # Save CSV
    header = ["Company", "Website", "Email", "Type", "Location", "Address", "Phone", "Description", "Brands", "Detail URL"]
    with open("exhibitors.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(results)

    print("✅ Data saved to exhibitors.csv")
