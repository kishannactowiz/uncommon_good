import time
import requests


headers = {
    'accept': 'application/json',
    'accept-language': 'en-US,en;q=0.9',
    'content-type': 'text/plain;charset=UTF-8',
    'origin': 'https://www.uncommongoods.com',
    'priority': 'u=1, i',
    'referer': 'https://www.uncommongoods.com/',
    'sec-ch-ua': '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'cross-site',
    'sec-fetch-storage-access': 'active',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
    # 'cookie': 'xnpe_cec1078a-7294-11ee-9888-d688986d4fe0=00f9f073-370e-42f5-b158-b8d7b448ce6b',
}


def getPageData(url, retries=3):
    for attempt in range(retries):
        response = requests.get(url, headers=headers, timeout=25)
        if response.status_code == 200:
            return response.text
        elif response.status_code == 429:
            time.sleep(5)
        else:
            return response

    return None 