import scrapy
import re


class QuotesSpider(scrapy.Spider):
    name = "quotes"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com/"]

    def parse(self, response):
        # 1. Determine the current page number
        # If "page/x" is in the URL, use x. If not (homepage), assume 1.
        page_match = re.search(r'page/(\d+)', response.url)
        page_number = int(page_match.group(1)) if page_match else 1
        
        # Pinpoint the body of the html which contains all the data we need
        body = response.xpath('/html/body/div/div[2]/div[1]')
        
        # Next identify and isolate the section containing the list of quotes
        # The span section containing the quotes has a class='text'
        
        quotes = body.xpath('./div[contains(@class, "quote")]')
        
        # iterate through each quote in the list
        for i, quote in enumerate(quotes):
            # Identify the section containing the quote text
            text = quote.xpath('./span[contains(@class, "text")]/text()').get()
            
            # remove the quotation marks around the quotes
            if text:
                text = text.strip('“”"')
            
            # Identify the authors
            author = quote.xpath('./span/small[contains(@class, "author")]/text()').get()
            
            # Identify tags
            tags = quote.xpath('./div[contains(@class, "tags")]/meta[@class="keywords"]/@content').get()
            
            
            # 3. Create a global rank
            # Page 1, Item 0 -> Rank 100
            # Page 1, Item 1 -> Rank 101
            # Page 2, Item 0 -> Rank 200
            # This ensures strict ordering across all pages.
            rank = (page_number * 100) + i
            
            
            # Store the data we have so far in a dictionary
            items = {
                     "rank": rank, # We add this for sorting
                     "Quote":text, 
                     "Author": author,  
                     "Tags": tags,
                     # Initialize the other columns as None so the CSV structure is consistent
                     "Author_Full_Name": None,
                     "Date_of_Birth": None,
                     "Place_of_Birth": None
                     }
            
            # Get author links
            author_link = quote.xpath('./span/a/@href').get()
            if author_link:
                absolute_author_url = response.urljoin(author_link)

                # Pass the 'item_data' to the next function using 'meta'.
                yield scrapy.Request(
                    url=absolute_author_url,
                    dont_filter=True, # disable filtering
                    callback=self.parse_author,
                    meta={'item': items} # Pass data to the next function
                )
            else:
                # If no link, just yield what we have
                yield items
                
        # # The "Next" button is on the main page, so we handle it in parse()
        next_page_url = response.xpath('//li[contains(@class, "next")]/a/@href').get()
        if next_page_url:
            # Use response.follow (shorthand for urljoin + Request)
            yield response.follow(next_page_url, callback=self.parse)
                
    def parse_author(self, response):
        # Retrieve the data passed from the previous function
        item = response.meta['item']
        
        # Extract the specific data from the Author Page
        # Author's Full name
        author_name = response.xpath('//h3[contains(@class, "author-title")]/text()').get()
        
        # Date of birth
        birth_date = response.xpath('//span[@class="author-born-date"]/text()').get()
        
        # Place of birth
        place_of_birth = response.xpath('//span[@class="author-born-location"]/text()').get()
        if place_of_birth and place_of_birth.startswith('in '):
            place_of_birth = place_of_birth[3:] # Remove first 3 chars ("in ")
        
        # Add new data to the item
        item['Author_Full_Name'] = author_name.strip() if author_name else None
        item['Date_of_Birth'] = birth_date
        item['Place_of_Birth'] = place_of_birth
        
        # Finally, yield the complete item
        yield item
            
            
            
            