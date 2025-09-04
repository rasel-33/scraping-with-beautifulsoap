# WindEnergy Hamburg Exhibitor Directory Scraper  

This project is a demo web scraping solution built in **Python** to extract company details from the [WindEnergy Hamburg Exhibitor Directory](https://www.windenergyhamburg.com/exhibit-visit/exhibitor-directory).  

## 📌 Project Overview  
The scraper automatically navigates through the exhibitor directory, clicks on **“Load More”** buttons, expands **“Read More”** sections, and extracts structured company data such as:  
- Company Name  
- Address  
- Phone Number  
- Website  
- Email  

The extracted data is saved into a clean **CSV file** for easy use.  

## 🚀 Features  
- Handles dynamic content with Selenium  
- Automatically loads all exhibitors  
- Extracts hidden details like website & email icons  
- Error handling for missing or duplicate data  
- Clean CSV/Excel output  

## 🛠️ Tech Stack  
- **Language**: Python  
- **Libraries**: Selenium, BeautifulSoup, Pandas  

## 📂 Output Example  
```csv
Company Name, Address, Phone, Website, Email
2EN Single Member S.A., Site Pologos 35002 Amfiklia, Greece, +30 223-4029150, info@2en.com, https://www.2en.com
...
