# Quotes_Author_Scraper
The task i set to accomplish in this project is scraping the website Quotes to Scrape [https://quotes.toscrape.com/] and extracting required data points from both the main quotes pages and author profile pages

# My Approach using Scrapy and Pandas
- I started off by creating a new scrapy project  which creates a directory with multiple files which are properly organized. I also added a readme.md file as well as a requirement.txt file. The main project directory contains:
    - \quotes_author_spider\quotes_author_spider\__pycache__
    - \quotes_author_spider\quotes_author_spider\spiders
        - quotes.py
    - \quotes_author_spider\quotes_author_spider\__init__.py
    - \quotes_author_spider\quotes_author_spider\items.py
    - \quotes_author_spider\quotes_author_spider\middlewares.py
    - \quotes_author_spider\quotes_author_spider\pipelines.py
    - \quotes_author_spider\quotes_author_spider\settings.py

- I edited the quotes.py file (main scraping script otherwise called "Spider") to implement a two-stage, depth-first strategy designed to flatten data points obtained from two different types of pages (Main quotes page and Author's about page) into a single data structure while strictly preserving the order of the elements. 

- I did this by Initializing a dictionary with all required keys with the Author_Full_Name,Date_of_Birth,Place_of_Birth fields set to None inside the first parse function. 

- This ensures that even if the spider fails to reach the author page (or if the link is missing), the output CSV will still have a consistent column structure, preventing "missing column" errors in data processing.

- I performed data cleaning immediately during extraction rather than waiting for post-processing:
    - Smart Quotes: Stripping curly quotes from the text
    - String Slicing: Detecting and removing the prefix "in " from the Place of Birth string.
    - Removing duplicates

- The final result is saved in 2 seperate csv files, one containing the quotes, author and tags and the other containing the author's full name, date of birth and place of birth.



# Handling Pagination

- I handled pagination within the main "parse" method in the "quotes.py" file. After processing all quotes on the current page, the spider locates the "Next' button and recursively calls self.parse on the new url, ensuring the spider traverses the entire website automatically.

# Handling Navigation

- Instead of scraping the quote and the author details seperately and joining them later, i used a pass-forward approach. Beginning at the homepage (page 1), for each listed quote:
    - Use a for loop to iterate through the list of quotes.
    - First scrape the "Quote", "Author" and "Tags".
    - Store this partial data into a python dictionary (items).
    - Retrieve the link to the author's page (about) and use "response.urljoin" to get the full weblink.
    - Fetch the author's page.
    - The parse_author function receives this data along with the items dictionary which was passed as meta data, extracts the Author's Full Name, Date of Birth, Place of Birth, adds them to the items dictionary and yield the final combined result.

- I then retrieve the link for the next page if it exists, and parse the relevant data points shown above in a recursive manner.

- Once the last page is reached and all required data have been obtained, i used the pandas libary in the pipeline.py script to split and save the scrapped data in two separate csv files:
    - "\quotes_author_spider\quotes.csv" Having 3 columns [Quote,Author,Tags]
    - "\quotes_author_spider\author_details.csv": Having 3 columns [Author_Full_Name,Date_of_Birth,Place_of_Birth]


# Challenge Encountered: Scrapy does not Preserve Order.

- Since Scrapy is asynchronous (it processes requests in parallel, not sequentially), the output order is usually random. I solved this by implementing a custom quotes rank using:
    - Regex Page Extraction: Extracting the current page number from the URL.
    - Mathematical Indexing: Creating a helper "rank" column calculated as (Page number * 100) + Loop_Index
    - This assigns a unique, increasing ID to every quote (101, 102.....201, 202), allowing a pipeline (implemented seperately) to sort the data back into its original order later.

- This enabled my solution to keep the order of the quotes intact.


# Future Improvement: Improving the efficiency of the script.

- I started this process by enabling HTTP caching which saves the fetched html data. This helped because some authors had multiple quotes and their about page would have had to be visited. Instead the scripts uses a cached copy of the page, decreasing its runtime.

- I only implemented this since the quotes website only have static webpages.

- That been said, given enough time, perhaps i could future reduce the runtime of the script.


# How to run the script
- Using anaconda (Preferable)
    - Open anaconda prompt
    - Navigate to the project main/base folder (change directory).
    - You must be inside the folder that contains the scrapy.cfg file.
    - Activate your Virtual Environment (If you use one)
    - type "pip install -r requirements.txt" press enter
    - Once installed, type "scrapy crawl quotes" press enter

- Using a regular terminal
    - Open the terminal
    - Navigate to the project main/base folder (change directory).
    You must be inside the folder that contains the scrapy.cfg file.
    - Activate your Virtual Environment (If you use one) Windows (venv\Scripts\activate), Bash (source venv/bin/activate)
    - If you have multiple Python versions installed, you might need to use "pip3 install -r requirements.txt" or "python -m pip install -r requirements.txt".
    - Once installed, type "scrapy crawl quotes" press enter


# Enjoy!!!
