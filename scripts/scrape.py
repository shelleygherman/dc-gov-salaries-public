from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait

import pandas as pd
import os
from datetime import datetime



def get_soup():
    """"Set up connection to the url and return parsed html."""
    
    global DRIVER
    DRIVER = webdriver.Chrome()
    DRIVER.get('https://dchr.dc.gov/publicbodyinfo#gsc.tab=0')

    # Click "View Full List" button to show data
    view_button = DRIVER.find_element(By.XPATH, '//*[@id="app"]/div/div/div[1]/div[1]/div[3]/div[2]/button')
    DRIVER.execute_script("arguments[0].click();", view_button)

    # Set wait 
    revealed = DRIVER.find_element(By.XPATH, '//*[@id="app"]/div/div/nav/div')
    wait = WebDriverWait(DRIVER, timeout=2)
    wait.until(lambda _ : revealed.is_displayed())
    
    # Get html and soup
    html = DRIVER.page_source

    soup = BeautifulSoup(html, 'html5lib') 

    return soup

def get_total_records(soup):
    """Return total number of records to collect."""

    total_records = int(soup.find('div', class_="p-paginator p-component active").find('span').get_text()[19:])
    return total_records

def get_date_updated(soup):
    """Return date data was last updated."""

    date_updated = soup.find(id="lastUpdated").string.split(' ')[2]
    return date_updated

def scrape_page(records_odd, records_even, id_):
    """Scrape data from a single page and return it in a DataFrame."""

    records = pd.DataFrame(columns = ['id', 
                                      'firstname', 
                                      'lastname', 
                                      'postitle', 
                                      'agency', 
                                      'grade', 
                                      'compensation', 
                                      'startdate', 
                                      'apptype'])

    records_lst = records_even + records_odd

    for r in records_lst:

    
        firstname  = r.find_all('td', class_="")[0].get_text()[10:]
        lastname  = r.find_all('td', class_="")[1].get_text()[9:]
        postitle  = r.find_all('td', class_="")[2].get_text()[14:]
        agency  = r.find_all('td', class_="")[3].get_text()[6:]
        grade  = r.find_all('td', class_="")[4].get_text()[5:]
        comp  = float(r.find_all('td', class_="")[5].get_text()[13:].replace(',', ''))
        startdate  = r.find_all('td', class_="")[6].get_text()[10:]
        apptype  = r.find_all('td', class_="")[7].get_text()[8:]

        records.loc[id_]  = [id_, firstname, lastname, postitle, agency, grade, comp, startdate, apptype]

        id_ += 1

    return records

def get_data():

    soup = get_soup()

    records = pd.DataFrame()
    total_records = get_total_records(soup)
    id_ = 0

    while len(records) < total_records:
    
        html_current = DRIVER.page_source
        soup_current = BeautifulSoup(html_current, 'html5lib')

        records_odd  = soup_current.find_all('tr', class_="p-row-odd")
        records_even = soup_current.find_all('tr', class_="p-row-even")

        new_records = scrape_page(records_odd, records_even, id_)
        records = pd.concat([records, new_records])

        next_button = DRIVER.find_element(By.XPATH, "//*[@id=\"app\"]/div/div/nav/div/button[3]")
        DRIVER.execute_script("arguments[0].click();", next_button)

        id_ += 10

    # append date last updated
    date_updated = get_date_updated(soup)
    records['lastupdated'] = date_updated
    
    return records, date_updated

if __name__ == "__main__":

    cwd = os.getcwd()

    records, date_updated = get_data()

    # add date_updated to path name
    month = datetime.strptime(date_updated, "%m/%d/%Y").strftime("%B")
    year = datetime.strptime(date_updated, "%m/%d/%Y").year
    date = month+str(year)

    records.to_csv(os.path.join(cwd, 'data/records_' + date + '.csv'), index=False)

    with open('data/lastupdated.txt', 'w') as f:
        f.write(date_updated)