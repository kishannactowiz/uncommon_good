import requests
import json
from requests.exceptions import RequestException


def default_reviews():
    return {
        "product": {},
        "reviews": []
    }
def fetch_product_reviews(api_url):
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()

        data = response.json()

        if "results" not in data or not data["results"]:
            print("No results found")
            return default_reviews()

        result = data["results"][0]
        rollup = result.get("rollup", {})

        # PRODUCT INFO
        product_info = {
            "average_rating": rollup.get("average_rating"),
            "rating_count": rollup.get("rating_count"),
            "total_reviews": rollup.get("review_count"),
            "recommended_ratio": rollup.get("recommended_ratio"),
        }

        # REVIEWS
        reviews_list = []

        for review in result.get("reviews", []):
            details = review.get("details", {})
            metrics = review.get("metrics", {})

            reviews_list.append({
                "headline": details.get("headline"),
                "comment": details.get("comments"),
                "user": details.get("nickname"),
                "rating": metrics.get("rating"),
            })

        return {
            "product": product_info,
            "reviews": reviews_list
        }

    except RequestException as e:
        print("Review request failed:", str(e))
        return default_reviews()
    except ValueError as e:
        print("Review parse failed:", str(e))
        return default_reviews()
    except Exception as e:
        print("Error:", str(e))
        return default_reviews()


# def save_to_json(data, filename="product_reviews.json"):
#     with open(filename, "w", encoding="utf-8") as f:
#         json.dump(data, f, indent=4, ensure_ascii=False)
#     return filename


# data = fetch_product_reviews("https://www.uncommongoods.com/br/power-reviews/m/9296/l/en_US/product/59999/reviews?apikey=cafe5d79-90fb-406e-81ff-1fd289f7932c")

# save_to_json(data)
# print(data)