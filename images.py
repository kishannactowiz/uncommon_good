import requests
import json
from urllib.parse import quote   # add this

def fetch_product_images(pid, product_url):
    try:
        headers = {
            "user-agent": "Mozilla/5.0"
        }
        
        # # Dynamic encoding
        encoded_pid = quote(f'"{pid}"', safe='')
        encoded_url = quote(f'"{product_url}"', safe='')

        url = (
            f"https://www.uncommongoods.com/br/search/"
            f"?account_id=5343"
            f"&request_type=search"
            f"&search_type=keyword"
            f"&fl=pid,title,thumb_image,thumb_image_alt,url"
            f"&rows=1"
            f"&fq=sku:({encoded_pid})"
            # f"&fq=pid:({encoded_pid})"
            f"&url={encoded_url}"
        )

        print(url)   # check generated URL

        res = requests.get(url, headers=headers, timeout=10)

        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(res.json(), f, indent=4)

        if res.status_code != 200:
            print("Failed:", res.status_code)
            return None

        data = res.json()

        docs = data.get("response", {}).get("docs", [])

        if not docs:
            return None

        item = docs[0]

        BASE_URL = "https://www.uncommongoods.com"

        return {
            "pid": item.get("pid"),
            "title": item.get("title"),
            "image": BASE_URL + item.get("thumb_image"),
            "product_url": BASE_URL + item.get("url")
        }

    except Exception as e:
        print("Error:", e)
        return None


# Pass normal values
data = fetch_product_images(
    "599990000002",
    "https://www.uncommongoods.com/product/10-in-1-convertible-shawl"
)

print(data)
