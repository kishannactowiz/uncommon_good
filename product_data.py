import requests
import json
import re
import html

def clean_dict(d):
    if isinstance(d, dict):
        return {
            k: clean_dict(v)
            for k, v in d.items()
            if v is not None and v != [] and v != {}
        }
    elif isinstance(d, list):
        return [clean_dict(i) for i in d if i is not None]
    return d

def fetch_product(url):

    slug = url.split("/product/")[-1].strip("/")

    api = (
        f"https://www.uncommongoods.com/assets/get/item/v2/"
        f"{slug}?chunks=item,item_media,bundle,attributes,vendor,key_features"
    )

    try:
        r = requests.get(api, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        r.raise_for_status()
        data = r.json()
    except requests.exceptions.RequestException as e:
        print("Product request failed:", str(e))
        return None
    except ValueError as e:
        print("Product JSON parse failed:", str(e))
        return None

    item = data.get("item", {})
    skus = item.get("skus", [])
    item_media = data.get("item_media", [])

    BASE_URL = "https://www.uncommongoods.com"


    #  CLEAN SIZE 
    size_info = item.get("size_info")

    if size_info:
        size_info = html.unescape(size_info)
        size_info = re.sub(r"<.*?>", "", size_info).strip()


    #  IMAGES 
    folder = str(item["item_id"])[:3] + "00"

    images = []

    for media in item_media:

        if media["media_type_id"] == 1:

            img = (f"{BASE_URL}/images/items/" f"{folder}/" f"{media['url']}_360px.jpg")

            images.append(img)

    # PRODUCT DATA (ONE RECORD)

    product = {

        "item_id": item.get("item_id"),

        "name": item.get("name"),

        "product_url": f"{BASE_URL}/product/{item.get('url')}",

        "description": item.get("long_desc"),

        "tag_line": item.get("tag_line"),

        "size_info": size_info,

        "materials": item.get("materials"),

        "care_instructions": item.get("care_instructions"),

        "images":images,

        "key_features": data.get("key_features", [])

    }

    # VARIANTS DATA (MULTIPLE RECORDS)

    variants = []

    for s in skus:

        sku = s["sku"]

        variant = {
            "sku": sku,

            "item_id": item.get("item_id"),

            "color": s.get("color"),

            "price": s.get("price"),

            "inventory": s.get("inventory"),

            "upc": s.get("upc"),

            "number_sold":s.get("number_sold"),

            "variant_url": f"{BASE_URL}/product/{item['url']}/{sku}"
        }
        variants.append(clean_dict(variant))

    return {
        "product":clean_dict(product),
        "variants": variants
    }

# # RUN
# url = "https://www.uncommongoods.com/product/10-in-1-convertible-shawl"

# data = fetch_product(url)

# with open("product2.json", "w", encoding="utf8") as f:
#     json.dump(data, f, indent=4, ensure_ascii=False)

# print("saved")