from concurrent.futures import ThreadPoolExecutor
from product_data import (fetch_product)
from review import ( fetch_product_reviews)
from db import (
    create_products_table,
    fetch_product_urls,
    insert_product,
    mark_product_url_done)
import requests
import gzip

create_products_table()
print("DONE")

# SAVE HTML

def get_page_html(url):

    headers = {
        "User-Agent":
        "Mozilla/5.0"
    }
    r = requests.get(url, headers=headers,timeout=20)
    
    return gzip.compress( r.text.encode("utf8") )

# PROCESS PRODUCT

def process_product(url):

    try:

        print("Started:",url )

        page_html = (get_page_html(url ))

        product_data = fetch_product(url)

        if not product_data or not isinstance(product_data.get("product"), dict):
            print("SKIPPED (product fetch failed):", url)
            return

        pid = product_data["product"].get("item_id")

        if pid is None:
            print("SKIPPED (missing item_id):", url)
            return
        review_api = (
            f"https://www.uncommongoods.com/"
            f"br/power-reviews/"
            f"m/9296/l/en_US/"
            f"product/{pid}/reviews"
            f"?apikey="
            f"cafe5d79-90fb-406e-81ff-1fd289f7932c"
        )
        reviews = fetch_product_reviews(review_api)
        if reviews is None:
            reviews = {
                "product": {},
                "reviews": []
            }
        final = {
            "product":product_data["product"],
            "variants":product_data["variants"],
            "reviews": reviews,
            "page_html": page_html
              }
        insert_product(final )

        mark_product_url_done(url)

        print("Finished:", pid )

    except Exception as e:

        print( "FAILED", url, e )
# MAIN

if __name__ == "__main__":

    urls = (fetch_product_urls())

    print( "Total urls:", len(urls))

    workers = 10
    with ThreadPoolExecutor(max_workers=workers) as executor:
        executor.map(process_product,urls)
    print( "DONE")
