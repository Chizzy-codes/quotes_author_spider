# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# # useful for handling different item types with a single interface
# from itemadapter import ItemAdapter


# class QuotesAuthorSpiderPipeline:
#     def process_item(self, item, spider):
#         return item




import pandas as pd
from itemadapter import ItemAdapter

class SplitCsvPipeline:
    def open_spider(self, spider):
        # Initialize an empty list to store items in memory
        self.items = []
        
    def process_item(self, item, spider):
        # Convert the Scrapy item to a standard dictionary and append to list
        # ItemAdapter ensures it works whether you use dicts or Scrapy Items
        self.items.append(ItemAdapter(item).asdict())
        return item

    def close_spider(self, spider):
        # This runs when the spider finishes.
        # We now have all data in self.items, so we don't need to read an external file.
        
        if not self.items:
            spider.log("No items were scraped.")
            return

        # Create a DataFrame from the list of dictionaries
        df = pd.DataFrame(self.items)
        
        # Sort by the 'rank' column we created
        if 'rank' in df.columns:
            df = df.sort_values(by='rank')
            # Drop the rank column so it doesn't appear in the final CSV
            df = df.drop(columns=['rank'])

        # Ensure the columns are in the specific order you want
        # (Scrapy is asynchronous, so column order can sometimes vary if not enforced)
        desired_order = [
            "Quote", "Author", "Tags", 
            "Author_Full_Name", "Date_of_Birth", "Place_of_Birth"
        ]
        
        # Reindex ensures columns exist even if some data is missing
        df = df.reindex(columns=desired_order)
        
        try:

            # 1. Create the first CSV (First 3 columns)
            # iloc[:, :3] means: all rows, columns 0 to 2
            df1 = df[['Quote','Author','Tags']].copy()
            
            # drop duplicates
            df1.drop_duplicates(inplace=True)
            
            # Save quotes csv file
            df1.to_csv('quotes.csv', index=False)
            spider.log("Successfully created quotes.csv")

            # 2. Create the second CSV (Remaining columns)
            # iloc[:, 3:] means: all rows, columns 3 to the end
            df2 = df[['Author_Full_Name','Date_of_Birth','Place_of_Birth']].copy()
            
            # drop duplicates
            df2.drop_duplicates(inplace=True)
            
            # Save quotes csv file
            df2.to_csv('author_details.csv', index=False)
            spider.log("Successfully created author_details.csv")

        except Exception as e:
            spider.log(f"Error splitting CSV: {e}")
            
    # else:
    #     spider.log(f"File {file_name} not found. Make sure to run with -o items.csv")