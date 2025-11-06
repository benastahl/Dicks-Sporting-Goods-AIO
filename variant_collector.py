import requests
import time
import re
from bs4 import BeautifulSoup

s = requests.session()

url_input = "https://www.dickssportinggoods.com/p/VARIANT/19jdnyjrdn1mdblckhly?color=white"
headers = {
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.150 Safari/537.36",
    "upgrade-insecure-requests": "1"
}
sku = input("SKU: ")
size = input("SIZE: ")


# config
class shoe:
    smallest_size = 3.5
    largest_size = 7


def collector():
    global sku, size
    while True:

        print("%s: %s" % (size, sku))

        print("finding sku for smallest size...")
        shoe.smallest_size = shoe.smallest_size*10
        size = int(size)*10
        smallest_size_trans = size - shoe.smallest_size
        smallest_size_trans = smallest_size_trans/10
        sku_trans = smallest_size_trans / .5
        smallest_sku = round(int(sku) - sku_trans)

        print(smallest_sku)

        time.sleep(5)
        exit(1)


if __name__ == '__main__':
    collector()
