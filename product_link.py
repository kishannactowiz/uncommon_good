import requests
from lxml import etree
from db import insert_urls, create_table


def fetch_product_urls(sitemap_url):

    create_table()

    try:

        response = requests.get(
            sitemap_url,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        print("Status:", response.status_code)

        if response.status_code != 200:
            print("Failed")
            return []

        root = etree.fromstring(
            response.content
        )

        all_urls = root.xpath(
            '//*[local-name()="loc"]/text()'
        )

        # Extract only product links
        product_urls = []

        for url in all_urls:

            if "/product/" in url:
                product_urls.append(url)

        print(
            f"Found {len(product_urls)} product URLs"
        )

        if product_urls:
            insert_urls(
                product_urls
            )

            print(
                f"Inserted {len(product_urls)} URLs"
            )

        return product_urls


    except Exception as e:

        print(
            f"Error: {e}"
        )

        return []


sitemap = "https://www.uncommongoods.com/sitemap.xml"

fetch_product_urls(
    sitemap
)