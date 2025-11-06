import json
import os
import sys
from os import path
import threading
import requests
import time
import re
from bs4 import BeautifulSoup
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA256
from datetime import datetime
from base64 import b64decode, b64encode
from discord_webhook import DiscordWebhook, DiscordEmbed
from requests.exceptions import SSLError
from json.decoder import JSONDecodeError
from pypresence import Presence
import logging
from PyInquirer import prompt

version = "1.0"
api_key = ""  # HYPER/METALABS API KEY (AUTH)
client_id = ''  # DISCORD RPC
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36"
dev_webhook_url = ''
public_webhook_url = ""


class Title:

    def __init__(self):
        self.checkouts = 0
        self.declines = 0

    def Update(self):
        os.system("title DSG MASTER BOT - CHECKOUTS: %s - DECLINES: %s" % (self.checkouts, self.declines))

    def Checkout(self):
        self.checkouts = self.checkouts + 1
        self.Update()

    def Decline(self):
        self.declines = self.declines + 1
        self.Update()


Title = Title()


class colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    LIGHT_BLUE = "\033[94m"
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    NONE = ''


# ENVIRON FILE CREATION PROCESS
tetra_storage = None
file_dividers = None
clear_method = None

if sys.platform == "win32":
    tetra_storage = os.getenv("HOMEDRIVE") + os.getenv("HOMEPATH") + "\\TetraAIO"
    file_dividers = "\\"
    clear_method = "cls"

# MAC
if sys.platform == "darwin":
    tetra_storage = os.getenv("HOME") + "/Applications/TetraAIO"
    file_dividers = "/"
    clear_method = "clear"

base_path = tetra_storage + file_dividers
tasks_file = tetra_storage + file_dividers + "tasks.json"
profiles_file = tetra_storage + file_dividers + "profiles.json"
proxies_file = tetra_storage + file_dividers + "proxy.json"
auth_file = tetra_storage + file_dividers + "auth.json"
webhook_file = tetra_storage + file_dividers + "webhook.json"
log_file = tetra_storage + file_dividers + "task logs"


def question(name, message, choices, q_type):
    answer = None
    questions = None

    if q_type == "list":
        questions = [
            {
                'type': q_type,
                'name': name,
                'message': message,
                "choices": choices
            }
        ]
    if q_type == "input":
        questions = [
            {
                'type': q_type,
                'name': name,
                'message': message,
            }
        ]

    try:
        answer = prompt(questions)[name]
    except KeyError:
        os.system(clear_method)
        main_menu()
    return answer


def json_read(filename, json_match):
    with open(filename, "r") as file_read:
        try:
            json_name = list(json_match.keys())[0]
            print("Attempting:", json_name)
            load = json.load(file_read)[json_name]
            print(colors.GREEN + "Data collected:", json_name + colors.END)
        except KeyError:
            print("KeyError")
            return False
        except JSONDecodeError:
            print("JSONDecodeError")
            return False
    return True


def environ(license_key):
    file_json_lib = {
        "TetraAIO": {},
        "task logs": {},
        "tasks.json": {
            "task_groups": []
        },
        "profiles.json": {
            "profile_groups": []
        },
        "proxy.json": {
            "proxy_lists": []
        },
        "webhook.json": {
            "success_webhook": "",
            "decline_webhook": ""
        },
        "auth.json": {
            "license": license_key
        }
    }

    for file in file_json_lib:

        base_file = base_path + file

        if file == "TetraAIO":
            base_file = tetra_storage

        if not path.exists(base_file):
            if file == "TetraAIO" or file == "task logs":
                os.mkdir(base_file, 700)
            else:
                if file == "auth.json":
                    if not license_key:
                        continue
                open(base_file, "x")
                writer(file_json_lib[file], base_file)

        else:
            if file == "TetraAIO" or file == "task logs":
                continue
            print("-------------------------------")
            json_response = json_read(base_file, file_json_lib[file])

            if not json_response:
                print(colors.FAIL + "Missing %s data. Dumping..." % file + colors.END)
                writer(file_json_lib[file], base_file)
    os.system(clear_method)


# MODULE


class checkout_summary:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/order-summary'
    form_data = {
        "headers": {
            "normalizedNames": {

            },
            "lazyUpdate": None
        },
        "withCredentials": True
    }


def utc2est():
    current = datetime.now().strftime("%m/%d/%y %H:%M:%S ")
    return str(current)


def rpc_start():
    t_stamp = datetime.now().timestamp()
    RPC = Presence(client_id)
    RPC.connect()

    RPC.update(state="Almost finished...", details="Cooking...", large_image='duck', large_text="RPC test",
               small_image='wrench', small_text='Under Maintenance', start=int(t_stamp))


def variant_decode(variant):
    variant = "W3sic2t1IjoiMjE1" + variant + "ifV0="
    return variant


def phone_decode(phone):
    phone = str(phone)

    phone = "(" + phone[0:3] + ")" + " " + phone[3:6] + "-" + phone[6:10]

    return phone


def confirm_variant(variant, proxy, site_preset):
    r = requests.session()

    r.cookies.set('DCSG-CART', variant, domain='www.dickssportinggoods.com')

    checkout_summary_post = r.post(checkout_summary.url, json=checkout_summary.form_data, headers=carts.headers,
                                   proxies=proxy)
    if checkout_summary_post.status_code == 400:
        print(utc2est(), site_preset, colors.FAIL + "Invalid variant." + colors.END)
        return False
    else:
        return True


class store_id:
    headers = {
        'user-agent': user_agent
    }


class atc:
    url = 'https://www.dickssportinggoods.com/api/v1/carts/contents/'
    params = {
        "qty": "1"
    }
    headers = {
        "host": "www.dickssportinggoods.com",
        "origin": "https://www.dickssportinggoods.com",
        "referer": "https://www.dickssportinggoods.com/p/jordan-kids-grade-school-jordan-1-mid-basketball-shoes-19jdnyjrdn1mdblckhly/19jdnyjrdn1mdblckhly",
        'user-agent': user_agent
    }


class carts:
    url = 'https://www.dickssportinggoods.com/api/v1/carts'
    headers = {
        'origin': 'https://www.dickssportinggoods.com',
        'referer': 'https://www.dickssportinggoods.com/OrderItemDisplay',
        'user-agent': user_agent
    }


class checkout_summary:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/order-summary'
    form_data = {
        "headers": {
            "normalizedNames": {

            },
            "lazyUpdate": None
        },
        "withCredentials": True
    }
    headers = {
        'user-agent': user_agent

    }


class determine_shipping:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/'
    headers = {
        "host": "www.dickssportinggoods.com",
        'referer': 'https://www.dickssportinggoods.com/DSGPaymentViewCmd?catalogId=12301&langId=-1&storeId=15108',
        'user-agent': user_agent
    }


class verify_shipping:
    url = 'https://avs.dickssportinggoods.com/avs/verifyAddress'
    headers = {
        'access-content-allow-origin': '*',
        'connection': 'keep-alive',
        'host': 'avs.dickssportinggoods.com',
        'origin': 'https://www.dickssportinggoods.com',
        'referer': 'https://www.dickssportinggoods.com/',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-site',
        'user-agent': user_agent
    }


class shipping_info:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/%s/addresses'
    headers = {
        'accept': 'application/json',
        'accept-language': 'en-US,en;q=0.9',
        'content-type': 'application/json',
        'host': 'www.dickssportinggoods.com',
        'origin': 'https://www.dickssportinggoods.com',
        'referer': 'https://www.dickssportinggoods.com/DSGBillingAddressView',
        'user-agent': user_agent
    }


class keyid:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/%s/payment/payment-processor/cybersource/public-key'
    headers = {
        'referer': 'https://www.dickssportinggoods.com/DSGPaymentViewCmd',
        "user-agent": user_agent
    }


class encryption:
    url = 'https://flex.cybersource.com/cybersource/flex/v1/tokens'
    headers = {
        "host": "flex.cybersource.com",
        'referer': 'https://www.dickssportinggoods.com/',
        'origin': 'https://www.dickssportinggoods.com',
        'user-agent': user_agent
    }


class leaf_redirect:
    url = 'https://1eaf.cardinalcommerce.com/EAFService/jsp/v1/redirect'
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
        'host': '1eaf.cardinalcommerce.com',
        'origin': 'https://www.dickssportinggoods.com',
        'referer': 'https://www.dickssportinggoods.com/',
        "Upgrade-Insecure-Requests": "1",
        'user-agent': user_agent
    }


class submit_cc:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/%s/payment/payment-processor'
    headers = {
        "connection": "keep-alive",
        "host": "www.dickssportinggoods.com",
        "origin": "https://www.dickssportinggoods.com",
        "referer": "https://www.dickssportinggoods.com/DSGPaymentViewCmd?catalogId=12301&langId=-1&storeId=15108",
        "user-agent": user_agent
    }


class submit_order:
    url = 'https://www.dickssportinggoods.com/api/v1/checkouts/'
    headers = {
        "access-control-allow-origin": "*",
        "dnt": "1",
        "pragma": "no-cache",
        'origin': 'https://www.dickssportinggoods.com',
        'referer': 'https://www.dickssportinggoods.com/DSGPaymentViewCmd?catalogId=12301&langId=-1&storeId=15108',
        'user-agent': user_agent
    }


def c_logger(message, ts, task_number, log_site_print, color):
    logging.basicConfig(filename=f"{tetra_storage}{file_dividers}task logs{file_dividers}%s.log" % ts,
                        format='%(message)s', level=logging.INFO)

    logging.info(str(utc2est()) + f"[TASK {task_number}] " + message)

    print(utc2est() + log_site_print, color + message + colors.END)


def dsg_module(dev_mode, bypass, delays, swap_sku, variant, proxy_list, task_count, profile_group, previous_task_count,
               success_webhook, decline_webhook, timestamp, decode_var):
    # STARTUP VARIABLE CONFIG

    http_bin_ip = None
    proxies = None
    IPv4 = None
    checkout_summary_post = None
    checkout_key = None
    address = None
    city = None
    state = None
    zip_code = None
    card_type = None
    request_id = None
    x_id = None
    payment_key = None
    processor_url = None
    MD = None
    PaReq = None
    host = None
    PaRes = None
    auth_enrollment_url = None
    Issuer_ID = None
    trans_id = None
    provider_id = None
    loaded = None
    variant_decoded = variant

    task_number = task_count + previous_task_count + 1
    if task_number <= 9:
        task_number = "0" + str(task_number)
    site_print = colors.BLUE + "[DSG]" + " (Task %s)" % task_number + colors.END
    c_logger("Starting session...", timestamp, task_number, site_print, colors.WARNING)

    s = requests.session()
    time.sleep(5)

    # Define Task Proxy
    if proxy_list:
        proxy = proxy_list[task_count]
        try:
            (IPv4, Port, username, password) = proxy.split(':')
            ip = IPv4 + ':' + Port
            proxies = {
                "http": "http://" + username + ":" + password + "@" + ip,
                "https": "http://" + username + ":" + password + "@" + ip,
            }
        except ValueError:
            c_logger("Invalid proxy.", timestamp, task_number, site_print, colors.FAIL)

            exit(1)

    else:
        proxy = None

    # Define Profile
    profile = profile_group[task_count % len(profile_group)]
    c_logger("PROFILE: " + profile["profile_name"], timestamp, task_number, site_print, colors.NONE)

    # Decode Variant
    if decode_var:
        variant_decoded = variant_decode(variant=variant)

    # Decode Phone
    phone = phone_decode(phone=profile["phone"])

    try:
        http_bin_ip = s.get("https://httpbin.org/ip", proxies=proxies, timeout=10)
    except requests.exceptions.Timeout:
        c_logger("Failed to start session... (Timeout)", timestamp, task_number, site_print, colors.FAIL)
        exit(1)
    except requests.exceptions.ConnectionError:
        c_logger("Failed to start session... (ConnectionError)", timestamp, task_number, site_print, colors.FAIL)
        exit(1)

    if proxy:
        c_logger("PROXY: " + http_bin_ip.json()["origin"], timestamp, task_number, site_print, colors.NONE)
    if not proxy:
        c_logger("LOCALHOST: " + http_bin_ip.json()["origin"], timestamp, task_number, site_print, colors.NONE)

    # Check for valid variant

    if not confirm_variant(variant=variant_decoded, site_preset=site_print, proxy=proxies):
        exit(1)

    # Store ID grab
    store_id_get = s.get(
        'https://www.dickssportinggoods.com/dcsg-ngx-home/homr/v2/api/v4/content?pageType=footer&name=default&chain=dsg',
        headers=store_id.headers, proxies=proxies)
    store_id_raw = store_id_get.json()["content"]["Footer Links"][0]["csvData"][1]["col"][0]["cats"][4]["u"]
    (r1, r2, r3, store_id_code) = store_id_raw.split('=')

    # ADD TO CART

    if dev_mode:
        print(utc2est(), site_print, colors.BLUE + "Adding to cart..." + colors.END)

    s.put(atc.url + swap_sku, params=atc.params, headers=atc.headers, proxies=proxies)

    c_logger('Beginning shipping phase...', timestamp, task_number, site_print, colors.WARNING)

    # Cart Information

    c_logger("Collecting cart information...", timestamp, task_number, site_print, colors.BLUE)

    s.get(carts.url, headers=carts.headers, proxies=proxies)

    # Create Checkout Session

    for cart_retry in range(4):
        checkout_summary_post = s.post(checkout_summary.url, json=checkout_summary.form_data, headers=carts.headers,
                                       proxies=proxies)
        if checkout_summary_post.status_code == 400:
            time.sleep(delays)
            if cart_retry == 3:
                c_logger("Cart retry failed. Exiting... [%s]" % cart_retry, timestamp, task_number, site_print,
                         colors.FAIL)
                exit(1)

            c_logger("Failed to cart. Retrying... [%s]" % cart_retry, timestamp, task_number, site_print, colors.FAIL)
            continue
        if checkout_summary_post.status_code == 422:
            c_logger("Error occurred. Please contact developer . [ERROR 115]", timestamp, task_number, site_print,
                     colors.FAIL)
            exit(1)

    try:
        checkout_key = checkout_summary_post.json()["checkout_key"]
    except Exception as exc:
        c_logger("Failed to get checkout key. [%s]" % exc, timestamp, task_number, site_print, colors.FAIL)
        exit(1)
    if not checkout_key:
        c_logger("Error occurred. Please contact developer . [ERROR 937]", timestamp, task_number, site_print,
                 colors.FAIL)
    shipping_key = checkout_summary_post.json()["cart"]["external_key"]

    # Determine Shipping 1

    if dev_mode:
        print(utc2est(), site_print, colors.CYAN + 'Determining shipping... (1)' + colors.END)

    s.get(determine_shipping.url + checkout_key, headers=determine_shipping.headers, proxies=proxies)

    c_logger("Verifying shipping address...", timestamp, task_number, site_print, colors.CYAN)

    # Verify Shipping Address

    verify_shipping_form_data = {
        "unverifiedAddress": {
            "addressLines": [
                profile["address_1"] + " " + profile["address_2"]
            ],
            "city": profile["city"],
            "state": profile["state"],
            "zipCode": profile["zip_code"],
            "country": "US"
        },
        "referenceCode": shipping_key,
        "originIdentifier": "CHECKOUT-UI"
    }

    verify_shipping_post = s.post(verify_shipping.url, json=verify_shipping_form_data, headers=verify_shipping.headers,
                                  proxies=proxies)
    decision = verify_shipping_post.json()["avsResult"]["decision"]

    if decision == "REJECT":
        c_logger("Failed to verify address. [%s]" % profile["profile_name"], timestamp, task_number, site_print,
                 colors.FAIL)
        exit(1)
    if decision == "ACCEPT":
        verified_address = verify_shipping_post.json()["verifiedAddress"]

        address = verified_address["addressLines"][0]
        city = verified_address["city"]
        state = verified_address["state"]
        zip_code = verified_address["zipCode"]
    if not address or not city or not state or not zip_code:
        c_logger("Error occurred. Please contact developer . [ADDRESS FALSE FAIL]", timestamp, task_number, site_print,
                 colors.FAIL)
        exit(1)

    # Input Shipping Info

    if dev_mode:
        print(utc2est(), site_print, colors.CYAN + "Putting shipping info..." + colors.END)

    shipping_form_data = {
        "first_name": profile["first_name"],
        "last_name": profile["last_name"],
        "address": address,
        "city": city,
        "state": state,
        "zipcode": zip_code,
        "country": "US",
        "phone": phone,
        "email": profile["email"]
    }
    shipping_info_put = s.put(shipping_info.url % checkout_key, json=shipping_form_data,
                              headers=shipping_info.headers, proxies=proxies)
    if shipping_info_put.status_code == 426:
        c_logger("Failed to input shipping.", timestamp, task_number, site_print, colors.FAIL)
        exit(1)

    # Post Shipping Info

    c_logger('Submitting shipping info...', timestamp, task_number, site_print, colors.CYAN)

    s.post(shipping_info.url % checkout_key, headers=shipping_info.headers, proxies=proxies)

    c_logger('Beginning checkout phase...', timestamp, task_number, site_print, colors.WARNING)

    if dev_mode:
        print(utc2est(), site_print, colors.CYAN + 'Getting Key ID...' + colors.END)

    # Determine shipping 2

    if dev_mode:
        print(utc2est(), site_print, colors.CYAN + 'Determining shipping... (2)' + colors.END)

    determine_shipping_two = s.get(determine_shipping.url + checkout_key, headers=determine_shipping.headers,
                                   proxies=proxies)

    # Key ID Get

    keyid_get = s.get(keyid.url % checkout_key, headers=keyid.headers, proxies=proxies)
    key_id = keyid_get.json()["key_id"]
    public_key = keyid_get.json()["der"]["public_key"]
    n_key = keyid_get.json()["jwk"]["n"]
    e = "AQAB"

    # Card RSA Encryption
    keyDER = b64decode(public_key)
    keyPub = RSA.importKey(keyDER)
    cipher = PKCS1_OAEP.new(key=keyPub, hashAlgo=SHA256)
    cipher_text = cipher.encrypt(str(profile["cc_number"]).encode())
    encrypt = b64encode(cipher_text)
    cc_encrypted = encrypt.decode('utf-8')

    # Card type process

    if profile["card_type"] == "AMEX":
        card_type = "003"
    if profile["card_type"] == "Visa":
        card_type = "001"
    if not card_type:
        c_logger("Failed to find CC type.", timestamp, task_number, site_print, colors.FAIL)
        exit(1)

    # public keys last 15 minutes

    c_logger('Encrypting CC...', timestamp, task_number, site_print, colors.CYAN)

    encryption_form_data = {
        "keyId": key_id,
        "cardInfo": {
            "cardNumber": str(cc_encrypted),
            "cardType": card_type,
            "cardExpirationMonth": str(profile["exp_month"]),
            "cardExpirationYear": str(profile["exp_year"])
        }
    }

    encryption_post = s.post(encryption.url, json=encryption_form_data, headers=encryption.headers, proxies=proxies)
    if encryption_post.status_code == 400:
        c_logger("Credit card number is invalid. [%s]" % profile["profile_name"], timestamp, task_number, site_print,
                 colors.FAIL)
        exit(1)
    try:
        request_id = encryption_post.json()["_embedded"]["icsReply"]["requestId"]
    except KeyError:
        c_logger("Error occurred. Please contact developer . [ERROR 666]", timestamp, task_number, site_print,
                 colors.FAIL)
        exit(1)
    signature = encryption_post.json()["signature"]
    token = encryption_post.json()["token"]
    masked_pan = encryption_post.json()["maskedPan"]
    card_type = encryption_post.json()["cardType"]
    enc_timestamp = encryption_post.json()["timestamp"]
    signed_field = encryption_post.json()["signedFields"]

    c_logger('Submitting info...', timestamp, task_number, site_print, colors.CYAN)

    # Submit Encryption Info (Encrypted CC, etc.)

    submit_cc_form_data = {
        "expireMonth": str(profile["exp_month"]),
        "expireYear": str(profile["exp_year"]),
        "decisionParameter": IPv4,
        "cvv": str(profile["cvv"]),
        "accountDisplay": None,
        "cardType": card_type,
        "flexPublicKey": {
            "key_id": key_id,
            "der": {
                "format": "X.509",
                "algorithm": "RSA",
                "public_key": public_key
            },
            "jwk": {
                "kty": "RSA",
                "use": "enc",
                "kid": key_id,
                "n": n_key,
                "e": e
            }
        },
        "token": {
            "keyId": key_id,
            "token": token,
            "maskedPan": masked_pan,
            "cardType": card_type,
            "timestamp": enc_timestamp,
            "signedFields": signed_field,
            "signature": signature,
            "discoverableServices": {},
            "_embedded": {
                "icsReply": {
                    "requestId": request_id,
                    "_links": {
                        "self": {
                            "href": "/cybersource/flex/search/v1/logs/tokenProvider/" + request_id
                        }
                    }
                }
            }
        }
    }

    submit_cc_post = s.put(submit_cc.url % checkout_key, json=submit_cc_form_data, headers=submit_cc.headers,
                           proxies=proxies)

    try:
        payment_key = submit_cc_post.json()["payment"]["payment_processor"]["external_key"]
    except KeyError:
        c_logger("Failed to submit cc. [%s]" % profile["profile_name"], timestamp, task_number, site_print, colors.FAIL)
        exit(1)
    order_key = submit_cc_post.json()["cart"]["external_key"]

    if profile["card_type"] != "AMEX":
        x_id = submit_cc_post.json()["payment"]["payment_processor"]["payer_authentication"]["x_id"]
        pa_req = submit_cc_post.json()["payment"]["payment_processor"]["payer_authentication"]["pa_req"]

        if not x_id:
            c_logger("Error occurred. Please contact developer . [ERROR 999]", timestamp, task_number, site_print,
                     colors.FAIL)
            exit(1)

        if dev_mode:
            print(utc2est(), site_print, colors.WARNING + colors.BOLD + "Beginning leaf decode..." + colors.END)

            print(utc2est(), site_print, colors.CYAN + 'Submitting PaReq code...' + colors.END)

        # PAYMENT PROCESSING
        # -------------------------------------------------------------------------------------------------------

        leaf_redirect_form_data = {
            "PaReq": pa_req,
            "MD": x_id,
            "TermUrl": 'https://www.dickssportinggoods.com/api/v1/checkouts/%s/payment/payment-processor/cybersource/auth-enrollment' % checkout_key + "?storeId=" + store_id_code + "&orderId=" + order_key + "&piId=" + payment_key + "&cId=3"
        }

        leaf_redirect_post = s.post(leaf_redirect.url, data=leaf_redirect_form_data, headers=leaf_redirect.headers,
                                    proxies=proxies)

        leaf_html = BeautifulSoup(leaf_redirect_post.text, 'html.parser')

        # Collect LEAF data (MD, URL, PaRes)

        for MD_key in leaf_html.find_all("input", {"name": 'MD'}):
            MD = MD_key["value"]
        for action in leaf_html.find_all("form", {'method': 'POST'}):
            processor_url = action['action']
        for get_PaReq in leaf_html.find_all("input", {"name": "PaReq"}):
            PaReq = get_PaReq["value"]

        if not processor_url:
            c_logger("Error occurred. Please contact developer . [ERROR 935]", timestamp, task_number, site_print,
                     colors.FAIL)
            c_logger("Logging processor info...", timestamp, task_number, site_print, colors.WARNING)
            logging.info(leaf_html)
            exit(1)
        if not MD:
            c_logger("Error occurred. Please contact developer . [ERROR 936]", timestamp, task_number, site_print,
                     colors.FAIL)
            exit(1)
        if not PaReq:
            c_logger("Error occurred. Please contact developer . [ERROR 937]", timestamp, task_number, site_print,
                     colors.FAIL)
            exit(1)

        # All Payment Processors
        verified_by_visa = re.findall("aacsw.3ds.verifiedbyvisa", processor_url)
        direct_dsg = re.findall("dickssportinggoods.com", processor_url)
        amex = re.findall("cap.attempts.securecode", processor_url)
        ThreeDSecure = re.findall("ThreeDSecure", processor_url)

        # Decide on Payment Processor
        if verified_by_visa:
            c_logger("Payment processor: Verified by Visa (3DS)", timestamp, task_number, site_print, colors.WARNING)

        elif amex:
            c_logger("Payment processor: AMEX", timestamp, task_number, site_print, colors.WARNING)

        elif ThreeDSecure:
            c_logger("Payment processor: 3DSecure", timestamp, task_number, site_print, colors.WARNING)

        elif direct_dsg:
            c_logger("Payment processor: Direct DSG", timestamp, task_number, site_print, colors.WARNING)

        else:
            c_logger("Payment processor: Unknown", timestamp, task_number, site_print, colors.WARNING)
            c_logger("Logging processor info... please contact developer", timestamp, task_number, site_print,
                     colors.WARNING)
            logging.info(leaf_html)

        if ThreeDSecure:
            host = "authentication.cardinalcommerce.com"
        elif verified_by_visa:
            host = "aacsw.3ds.verifiedbyvisa.com"
        elif amex:
            host = "cap.attempts.securecode.com"

        if dev_mode:
            print(utc2est(), site_print, colors.CYAN + "Submitting processor info..." + colors.END)

        class processor:
            headers = {
                "host": host,
                'origin': 'https://1eaf.cardinalcommerce.com',
                'referer': 'https://1eaf.cardinalcommerce.com/',
                'user-agent': user_agent
            }
            form_data = {
                "PaReq": PaReq,
                "TermUrl": 'https://1eaf.cardinalcommerce.com/EAFService/jsp/v1/term',
                "MD": MD
            }

        processor_post = s.post(url=processor_url, data=processor.form_data, headers=processor.headers, proxies=proxies)
        processor_html = BeautifulSoup(processor_post.text, 'html.parser')

        if not ThreeDSecure:

            for PaRes_find in processor_html.find_all("input", {"name": "PaRes"}):
                PaRes = PaRes_find["value"]
            if not PaRes:
                c_logger("Failed to process. please contact developer [%s]" % profile["profile_name"], timestamp,
                         task_number, site_print, colors.FAIL)
                c_logger("Logging processor info...", timestamp, task_number, site_print, colors.WARNING)
                logging.info(processor_html)
                exit(1)

            if dev_mode:
                print(utc2est(), site_print, colors.CYAN + "Submitting PaRes code..." + colors.END)

            class term:
                url = "https://1eaf.cardinalcommerce.com/EAFService/jsp/v1/term"
                headers = {
                    "user-agent": user_agent,
                    "upgrade-insecure-requests": "1",
                    "host": "1eaf.cardinalcommerce.com",
                    "origin": host,
                    "referer": processor_url
                }
                form_data = {
                    "PaRes": PaRes,
                    "MD": MD
                }

            term_post = s.post(url=term.url, data=term.form_data, headers=term.headers, proxies=proxies)

            term_html = BeautifulSoup(term_post.text, 'html.parser')

            for auth_enrollment_url_find in term_html.find_all("form", {"target": "_parent"}):
                auth_enrollment_url = auth_enrollment_url_find["action"]
            if not auth_enrollment_url:
                c_logger("Failed to process. please contact developer [%s]" % profile["profile_name"], timestamp,
                         task_number, site_print, colors.FAIL)

            # PARES FINAL POST

            class auth_enrollment:
                headers = {
                    "host": "www.dickssportinggoods.com",
                    'origin': 'https://1eaf.cardinalcommerce.com',
                    'referer': 'https://1eaf.cardinalcommerce.com/',
                    'user-agent': user_agent
                }
                form_data = {
                    "PaRes": PaRes,
                    "MD": x_id
                }

            PaRes_post = s.post(auth_enrollment_url, data=auth_enrollment.form_data, headers=auth_enrollment.headers,
                                proxies=proxies)

            if PaRes_post.status_code == 400:
                c_logger("Failed to process payment.", timestamp, task_number, site_print, colors.FAIL)
                c_logger("Logging processor info...", timestamp, task_number, site_print, colors.WARNING)
                logging.info(str(PaRes_post.text))
                exit(1)

        if ThreeDSecure:
            for Issuer_find in processor_html.find_all('input', {"name": "IssuerId"}):
                Issuer_ID = Issuer_find["value"]
            for trans_find in processor_html.find_all("input", {"name": "TransactionId"}):
                trans_id = trans_find["value"]
            for provider_find in processor_html.find_all("input", {"name": "ProviderId"}):
                provider_id = provider_find["value"]

            if not Issuer_ID or not trans_id or not provider_id:
                c_logger("3DSecure processing failed. please contact developer.", timestamp, task_number, site_print,
                         colors.FAIL)
                c_logger("Logging processor info... please contact developer", timestamp, task_number, site_print,
                         colors.WARNING)
                logging.info(processor_html)

            class risk:
                url = "https://authentication.cardinalcommerce.com/Api/NextStep/ProcessRisk"
                headers = {
                    "host": "authentication.cardinalcommerce.com",
                    "origin": "https://authentication.cardinalcommerce.com",
                    "referer": processor_url
                }
                form_data = {
                    "TransactionId": trans_id,
                    "DeviceId": trans_id,
                    "ProviderType": "TM",
                    "ProviderId": provider_id,
                    "IssuerId": Issuer_ID,
                    "X-Requested-With": "XMLHttpRequest",
                    "X-HTTP-Method-Override": "FORM"
                }

            risk_post = s.post(risk.url, data=risk.form_data, headers=risk.headers)

            class choice:
                url = "https://authentication.cardinalcommerce.com/CHOICE/" + Issuer_ID
                headers = {
                    "host": "authentication.cardinalcommerce.com",
                    "origin": "https://authentication.cardinalcommerce.com",
                    "referer": processor_url,
                    "user-agent": user_agent
                }
                form_data = {
                    "TransactionId": trans_id,
                    "GroupId": "Visa",
                    "Type": "",
                    "NextStepChoiceType": "",
                    "IssuerId": Issuer_ID,
                    "languageCode": "en_US"
                }

            choice_post = s.post(choice.url, data=choice.form_data, headers=choice.headers, )

    # Submit Order
    c_logger("Submitting order...", timestamp, task_number, site_print, colors.CYAN)
    cookie_ts = datetime.now()
    for determine_retry in range(99999):
        s.cookies.set('DCSG-CART', variant_decoded, domain='www.dickssportinggoods.com')
        try:
            determine_shipping_get = s.get(determine_shipping.url + checkout_key,
                                           headers=determine_shipping.headers, proxies=proxies,
                                           timeout=12)
            if determine_shipping_get.status_code == 422:
                if not loaded:
                    product_loaded = re.findall("out of stock", str(determine_shipping_get.json()))
                    if product_loaded:
                        c_logger("Product loaded. Adapting...", timestamp, task_number, color=colors.WARNING,
                                 log_site_print=site_print)
                        response_message = determine_shipping_get.json()["ui_messaging"]["message"]

                        (p1, p2) = response_message.split("empty now. ")
                        (product_model, p3) = p2.split(" is currently")
                        site_print_insert = "[" + product_model + "]"
                        site_print = colors.BLUE + "[DSG]" + " (Task %s) " % task_number + colors.END + site_print_insert + colors.END
                        loaded = True
                c_logger("Item OOS, retrying... [" + str(determine_retry) + "]", timestamp, task_number, site_print,
                         colors.FAIL)
                time.sleep(delays)
                continue
        except Exception as exc:
            c_logger("%s exception occurred, resetting connection..." % exc, timestamp, task_number, site_print,
                     colors.FAIL)
            s.get("https://httpbin.org/ip", proxies=proxies)
            continue

        else:
            determine_shipping_ts = datetime.now()
            for submit_order_retry in range(9999):
                c_logger("Submitting", timestamp, task_number, site_print, colors.NONE)
                submit_order_post = s.post(submit_order.url + checkout_key, headers=submit_order.headers,
                                           proxies=proxies)
                if submit_order_post.status_code == 422:
                    time.sleep(delays)
                    s.cookies.set('DCSG-CART', variant_decoded, domain='www.dickssportinggoods.com')
                    c_logger("Item OOS on submit, retrying... [" + str(submit_order_retry) + "]", timestamp,
                             task_number, site_print, colors.NONE)
                    continue
                else:
                    submit_tc = datetime.now()

                    submit_time_elapsed = submit_tc - cookie_ts
                    determine_shipping_time_elapsed = determine_shipping_ts - cookie_ts
                    post_order_time_elapsed = submit_tc - determine_shipping_ts
                    (r1, r2, submit_time) = str(submit_time_elapsed).split(':')
                    (r1, r2, determine_shipping_time) = str(determine_shipping_time_elapsed).split(':')
                    (r1, r2, post_order_time) = str(post_order_time_elapsed).split(':')

                    try:
                        image_identifier = "https:" + determine_shipping_get.json()["cart"]["items"][0]["images"][0]
                    except KeyError:
                        c_logger("Failed to collect product info after submit. Logging...", timestamp, task_number,
                                 site_print, colors.FAIL)
                        c_logger("DET_SHIP: " + str(determine_shipping_get.json()), timestamp, task_number, site_print,
                                 colors.NONE)
                        c_logger("SUB_ORDER: " + str(submit_order_post.json()), timestamp, task_number, site_print,
                                 colors.NONE)
                        timestamp_log = "Submit Time: " + str(submit_time) + " DET SHIP Time: " + str(
                            determine_shipping_time) + " Post Order Time: " + str(post_order_time)
                        c_logger(timestamp_log, timestamp, task_number, site_print, colors.NONE)
                        exit(1)
                    product_name = determine_shipping_get.json()["cart"]["items"][0]["description"][0]
                    product_color = determine_shipping_get.json()["cart"]["items"][0]["description"][1]

                    def dev_webhook(checkout, color):
                        with open(auth_file, "r") as auth_read:
                            auth_load = json.load(auth_read)
                            license_key = auth_load["license"]
                        license_details = get_license(license_key=license_key)

                        webhook = DiscordWebhook(url=dev_webhook_url)

                        # create embed object for webhook
                        embed = DiscordEmbed(title='Dicks Sporting Goods %s' % checkout, description=product_name,
                                             color=color)

                        # set image
                        embed.set_image(
                            url=image_identifier)

                        # set footer
                        embed.set_footer(text='Tetra AIO')

                        # set timestamp (default is now)
                        embed.set_timestamp()

                        # add fields to embed
                        embed.add_embed_field(name='Color', color=15987431, value=product_color)
                        embed.add_embed_field(name='Submit time', color=15987431, value=str(submit_time_elapsed))
                        if bypass:
                            embed.add_embed_field(name='Determine shipping time', color=15987431,
                                                  value=str(determine_shipping_time_elapsed))
                        embed.add_embed_field(name='Post order time', color=15987431,
                                              value=str(post_order_time_elapsed))
                        embed.add_embed_field(name='Bypass', color=15987431, value=bypass)
                        embed.add_embed_field(name='Variant', color=15987431, value="||" + variant + "||")

                        # add embed object to webhook
                        webhook.add_embed(embed)

                        webhook.execute()

                    def public_webhook(checkout, color):
                        webhook = DiscordWebhook(url=public_webhook_url)

                        # create embed object for webhook
                        embed = DiscordEmbed(title='Dicks Sporting Goods %s' % checkout, description=product_name,
                                             color=color)

                        # set image
                        embed.set_image(
                            url=image_identifier)

                        # set footer
                        embed.set_footer(text='Tetra AIO')

                        # set timestamp (default is now)
                        embed.set_timestamp()

                        # add fields to embed
                        embed.add_embed_field(name='Color', color=15987431, value=product_color)
                        if decode_var:
                            embed.add_embed_field(name='Variant', color=15987431, value="||" + variant + "||")
                        embed.add_embed_field(name='Submit time', color=15987431, value=str(submit_time_elapsed))

                        # add embed object to webhook
                        webhook.add_embed(embed)

                        webhook.execute()

                    def private_webhook(checkout):

                        webhook_url = None
                        color = None
                        if checkout == "Success":
                            color = 160087
                            webhook_url = success_webhook
                        if checkout == "Declined":
                            color = 14575732
                            webhook_url = decline_webhook

                        webhook = DiscordWebhook(url=webhook_url)

                        # create embed object for webhook
                        embed = DiscordEmbed(title='Dicks Sporting Goods %s' % checkout, description=product_name,
                                             color=color)

                        # set image
                        embed.set_image(
                            url=image_identifier)

                        # set footer
                        embed.set_footer(text='Tetra AIO')

                        # set timestamp (default is now)
                        embed.set_timestamp()

                        # add fields to embed
                        embed.add_embed_field(name='Color', color=15987431, value=product_color)
                        embed.add_embed_field(name='Submit time', color=15987431, value=str(submit_time_elapsed))
                        embed.add_embed_field(name='Profile', color=15987431,
                                              value="||" + profile["profile_name"] + "||")
                        embed.add_embed_field(name='Proxy', color=15987431, value="||" + proxy + "||")
                        embed.add_embed_field(name='Variant', color=15987431, value="||" + variant + "||")
                        if checkout == "Success":
                            embed.add_embed_field(name='Order number', color=15987431, value="||" + order_key + "||")

                        # add embed object to webhook
                        webhook.add_embed(embed)

                        webhook.execute()

                    if submit_order_post.status_code == 402:
                        c_logger(str(submit_order_post.json()), timestamp, task_number, site_print, colors.NONE)
                        c_logger("Declined. Use another shipping address.", timestamp, task_number, site_print,
                                 colors.FAIL)
                        if dev_webhook_url:
                            dev_webhook(checkout="Declined", color=14575732)

                        if public_webhook_url:
                            public_webhook(checkout="Declined", color=14575732)

                        if decline_webhook:
                            private_webhook("Declined")
                            Title.Decline()
                        exit(1)

                    else:
                        c_logger(str(submit_order_post.json()), timestamp, task_number, site_print, colors.NONE)
                        c_logger("Checkout success.", timestamp, task_number, site_print, colors.GREEN)

                        if dev_webhook_url:
                            dev_webhook(checkout="Success", color=160087)

                        if public_webhook_url:
                            public_webhook(checkout="Success", color=160087)

                        if success_webhook:
                            private_webhook("Success")
                            Title.Checkout()
                        exit(1)


# Functions


def writer(data, filename):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)


def eop():
    eop_answer = question(name="EOP Choose", message="Choose an exit method:", choices=["Main Menu", "Exit"],
                          q_type="list")

    if eop_answer == "Main Menu":
        main_menu()

    if eop_answer == "Exit":
        os.system(clear_method)
        exit(1)


# TASKS

def list_task_group(raw):
    # Collect Task Group Storage

    with open(tasks_file, "r") as task_group_storage_raw:

        task_group_storage = json.load(task_group_storage_raw)

        tasks_list = task_group_storage["task_groups"]

        task_group_list = []

        for all_task_groups in range(len(tasks_list)):
            task_group = tasks_list[all_task_groups]

            task_group = list(task_group.keys())[0]

            if not raw:
                print(task_group)

            task_group_list.append(task_group)
        if not raw:
            eop()

    return task_group_list


def remove_task_group():
    task_group_list = list_task_group(raw=True)

    task_group_answer = question(name="Task Group", message="Choose a task group", choices=task_group_list,
                                 q_type="list")
    with open(tasks_file, "r") as task_read:
        task_load = json.load(task_read)

        for task_group_loop in range(len(task_load["task_groups"])):
            task_group = task_load["task_groups"][task_group_loop]

            task_group = list(task_group.keys())[0]

            if task_group != task_group_answer:
                continue
            task_load["task_groups"].remove(task_load["task_groups"][task_group_loop])

            with open(tasks_file, "w") as task_write:

                writer(data=task_load, filename=tasks_file)
                print("Successfully removed:", task_group)
                eop()


def create_task_group():
    # Create task group process

    task_group_name_input = False
    proxy_answer = False
    delay = False
    profile_answer = False
    try:
        task_group_name_input = question(name="Task Group Name", message="Enter a task group name:", choices=[],
                                         q_type="input")

        # Profile group selection

        profile_group_all = list_profile_group(raw=True)

        profile_answer = question(name="Create Profile Group Choose", message="Choose a profile group",
                                  choices=profile_group_all, q_type='list')

        # Proxy list selection

        proxy_list_all = list_proxy_list(raw=True)
        proxy_list_all.extend(["LOCALHOST"])

        proxy_answer = question(name="Proxy List Choose", message="Choose a proxy list", choices=proxy_list_all,
                                q_type='list')
        delay = int(question(name="Delay", message="Delay", choices=[], q_type="input"))
    except KeyboardInterrupt:
        main_menu()
    except IndexError:
        os.system(clear_method)
        print(colors.FAIL + "Create profiles before creating a task group." + colors.END)
        main_menu()

    task_group_append = {
        task_group_name_input: [],
        "proxy_list": proxy_answer,
        "profile_group": profile_answer,
        "delay": delay
    }

    task_group_append = task_group_append.copy()

    with open(tasks_file) as task_group_write:
        task_group_list = json.load(task_group_write)
        task_group_list["task_groups"].append(task_group_append)
        writer(data=task_group_list, filename=tasks_file)
    print("Created task group: %s" % task_group_name_input)
    eop()


# PROXIES

def list_proxy_list(raw):
    with open(proxies_file, "r") as proxies_read:
        proxy_group_storage = json.load(proxies_read)

        proxy_groups = proxy_group_storage["proxy_lists"]

        proxy_group_list = []

        for proxy_list_loop in range(len(proxy_groups)):
            proxy_group = proxy_groups[proxy_list_loop]

            proxy_group = list(proxy_group.keys())[0]

            if not raw:
                print(proxy_group)

            proxy_group_list.append(proxy_group)

        if not raw:
            eop()

    return proxy_group_list


def remove_proxy_list():
    proxy_list_list = list_proxy_list(raw=True)

    proxy_list_list = proxy_list_list.append("Go back")

    proxy_list_answer = question(name="Choose proxy list", message="Choose a proxy list", choices=proxy_list_list,
                                 q_type='list')

    if proxy_list_answer == "Go back":
        os.system(clear_method)
        main_menu()

    with open(proxies_file, "r") as proxy_read:
        proxy_load = json.load(proxy_read)

        for proxy_list_loop in range(len(proxy_load["proxy_lists"])):
            proxy_list = proxy_load["proxy_lists"][proxy_list_loop]

            proxy_list = list(proxy_list.keys())[0]

            if proxy_list != proxy_list_answer:
                continue
            proxy_load["proxy_lists"].remove(proxy_load["proxy_lists"][proxy_list_loop])

            with open(proxies_file, "w") as proxy_write:

                writer(data=proxy_load, filename=proxies_file)
                print("Successfully removed:", proxy_list)
                exit(1)


def create_proxy_list():
    proxy_list_path = input("Proxy list (txt) path: ")

    proxy_list_name = input("Proxy list name: ")

    proxy_list = {proxy_list_name: []}

    with open(proxy_list_path, "r") as proxy_list_raw:
        for line in proxy_list_raw:
            stripped_line = line.strip()
            proxy_list[proxy_list_name].append(stripped_line)

    with open(proxies_file) as proxies_write:
        proxy_lists = json.load(proxies_write)
        proxy_lists["proxy_lists"].append(proxy_list)
        writer(data=proxy_lists, filename=proxies_file)
    print("Successfully created proxy group.")
    eop()


# PROFILES

def list_profile_group(raw):
    with open(profiles_file) as profile_write:
        profile_load = json.load(profile_write)

        profile_group_json_list = profile_load["profile_groups"]

        profile_group_list = []

        for list_all_profile_groups_loop in range(len(profile_group_json_list)):
            profile_group = profile_group_json_list[list_all_profile_groups_loop]

            profile_group = list(profile_group.keys())[0]

            if not raw:
                print(profile_group)

            profile_group_list.append(profile_group)
        if not raw:
            eop()
    return profile_group_list


def remove_profile_group():
    profile_group_list = list_profile_group(raw=True)

    profile_group_answer = question(name="Choose profile group", message="Choose a profile group",
                                    choices=profile_group_list, q_type='list')

    with open(profiles_file, "r") as profile_read:
        profile_load = json.load(profile_read)

        for profile_group_loop in range(len(profile_load["profile_groups"])):
            profile_group = profile_load["profile_groups"][profile_group_loop]

            profile_group = list(profile_group.keys())[0]

            if profile_group != profile_group_answer:
                continue
            profile_load["profile_groups"].remove(profile_load["profile_groups"][profile_group_loop])

            with open(profiles_file, "w") as profile_write:

                writer(data=profile_load, filename=profiles_file)
                print("Successfully removed:", profile_group)
                eop()


def create_profile_group():
    profile_name = input("Profile name: ")

    # Append new profile group to JSON

    with open(profiles_file) as profile_group_write:
        profile_group_load = json.load(profile_group_write)

        profile_group_list = profile_group_load["profile_groups"]

        profile_group_list.append({profile_name: []})

        writer(profile_group_load, filename=profiles_file)

    print("Profile group %s created." % profile_name)
    eop()


def create_profile():
    profile_group_list = list_profile_group(raw=True)

    # Choose Profile Group

    profile_group_answer = question(name="Profile Group", message="Choose a profile group",
                                    choices=list(profile_group_list), q_type='list')

    for find_profile_group_loop in range(len(profile_group_list)):
        profile_group_find = profile_group_list[find_profile_group_loop]

        if profile_group_find != profile_group_answer:
            continue

        profile_group_location = find_profile_group_loop

        # Input billing/shipping info

        input_profile_json = {
            "profile_name": input("Profile name: "),
            "first_name": input("First name: "),
            "last_name": input("Last name: "),
            "email": input("Email: "),
            "phone": input("Phone ((123) 123-1234): "),
            "address_1": input("First address: "),
            "address_2": input("Second address: "),
            "city": input("City: "),
            "zip_code": input("Zip code: "),
            "state": input("State (RI): "),
            "cc_number": input('CC number: '),
            "exp_month": input("Exp month (09): "),
            "exp_year": input("Exp year (2021): "),
            "cvv": input("CVV: "),
            "card_type": input("Card type: ")
        }

        # Dump billing/shipping info

        with open(profiles_file) as profile_write:
            profile_load = json.load(profile_write)

            profile_group = profile_load["profile_groups"][profile_group_location]

            profile_group_name = list(profile_group)[0]
            print("Profile group name:", profile_group_name)

            print("Creating profile...")
            profile_group[profile_group_name].append(input_profile_json)
            writer(data=profile_load, filename=profiles_file)
        eop()


# SETTINGS

def set_webhook():
    success_webhook = input("Success webhook url: ")
    decline_webhook = input("Decline webhook url: ")

    set_webhook_json = {
        "success_webhook": success_webhook,
        "decline_webhook": decline_webhook
    }

    writer(data=set_webhook_json, filename=webhook_file)
    print("New webhooks added.")
    eop()


# CREATE TASKS

def create_task():
    task_group_list = list_task_group(raw=True)

    # Choose Task Group

    task_group_answer = question(name="Task Group", message="Choose a task group", choices=list(task_group_list),
                                 q_type='list')

    for find_task_group_loop in range(len(task_group_list)):
        task_group_find = task_group_list[find_task_group_loop]

        if task_group_find != task_group_answer:
            continue

        variant = input("Task variant: ")
        task_count = False
        while True:
            try:
                task_count = int(input("Task count: "))
                break
            except ValueError:
                print(colors.FAIL + "Invalid task count." + colors.END)
                continue
        if not task_count:
            print(colors.FAIL + "Error occurred. Please contact developer. [TASK COUNT FALSE FAIL]")

        # Dump task information

        input_task_json = {
            "task_variant": variant,
            "task_count": task_count,
        }

        with open(tasks_file) as task_write:
            task_list = json.load(task_write)
            task_group = task_list["task_groups"][find_task_group_loop]
            task_group_name = list(task_group)[0]
            print("Task group name:", task_group_name)

            print("Creating task(s)...")
            task_group[task_group_name].append(input_task_json)
            writer(data=task_list, filename=tasks_file)
    eop()


# START TASKS

def start_task():
    task_group_list = list_task_group(raw=True)

    # Choose a Task Group

    task_group_answer = False
    try:
        task_group_answer = question(name="Task Group", message="Choose a Task Group:", choices=task_group_list,
                                     q_type="list")
    except TypeError:
        main_menu()

    # Look for Task Group

    for task_group_count in range(len(task_group_list)):

        task_group = task_group_list[task_group_count]

        if task_group != task_group_answer:
            continue

        with open(webhook_file, "r") as webhook_read:
            webhook_load = json.load(webhook_read)

            success_webhook = webhook_load["success_webhook"]
            decline_webhook = webhook_load["decline_webhook"]

        # Collect task info

        with open(tasks_file, "r") as task_read:
            task_load = json.load(task_read)

            task_group = task_load["task_groups"][task_group_count][task_group_answer]

            # print("Found", str(len(task_group)), "profiles.")
            task_count_num = 0
            for all_task_loop in range(len(task_group)):
                task_count_num = task_count_num + task_group[all_task_loop]["task_count"]
            if task_count_num == 0:
                print(colors.FAIL + "Create tasks to start this task group." + colors.END)
                eop()

            # TASK DATA COLLECTION

            for task_section in range(len(task_group)):

                task_variant = task_group[task_section]["task_variant"]
                task_count = task_group[task_section]["task_count"]
                proxy_list_name = task_load["task_groups"][task_group_count]["proxy_list"]
                profile_group_name = task_load["task_groups"][task_group_count]["profile_group"]
                delay = task_load["task_groups"][task_group_count]["delay"]

                # Configure delays

                delay /= 1000

                # Look for proxy list name

                if proxy_list_name == "LOCALHOST":
                    all_proxies = None
                else:
                    with open(proxies_file, "r") as proxy_read:
                        proxy_load = json.load(proxy_read)

                        for proxy_name_find in range(len(proxy_load["proxy_lists"])):

                            proxy_list = proxy_load["proxy_lists"][proxy_name_find]

                            proxy_list = list(proxy_list.keys())[0]

                            if proxy_list != proxy_list_name:
                                continue
                            if proxy_list == proxy_list_name:
                                all_proxies = proxy_load["proxy_lists"][proxy_name_find][proxy_list]
                                break

                # Look for profile group name

                with open(profiles_file, "r") as profile_read:
                    profile_load = json.load(profile_read)

                    for profile_name_find in range(len(profile_load["profile_groups"])):

                        profile_group = profile_load["profile_groups"][profile_name_find]

                        profile_group = list(profile_group.keys())[0]

                        if profile_group != profile_group_name:
                            continue
                        else:
                            all_profiles = profile_load["profile_groups"][profile_name_find][profile_group]
                            break

                if all_proxies:
                    if task_section != 0:
                        prev_task_count = 0
                        for prev_group_search in range(len(task_group)):
                            if prev_group_search == task_section:
                                break
                            prev_task_count = prev_task_count + task_group[prev_group_search]["task_count"]

                        all_proxies = all_proxies[prev_task_count:len(all_proxies)]
                        all_profiles = all_profiles[prev_task_count:len(all_profiles)]

                if task_section == 0:
                    prev_task_count = 0

                # PRE TASK START CHECKUP
                # -----------------------------------

                try:
                    all_profiles
                except UnboundLocalError:
                    print(colors.FAIL + "Could not find that profile group." + colors.END)
                    exit(1)
                try:
                    all_proxies
                except UnboundLocalError:
                    print(colors.FAIL + "Could not find that proxy list." + colors.END)
                    eop()

                if all_proxies:
                    if task_section == 0:
                        os.system(clear_method)
                        if task_count_num > len(all_proxies):
                            print(colors.FAIL + "More tasks than proxies. Please lower your task count." + colors.END)
                            eop()

                print(colors.WARNING + colors.UNDERLINE + "BEGINNING TASK SECT %s" % task_variant + colors.END)
                start_stamp = int(time.time())

                # START TASKS
                for task_run in range(task_count):
                    start_task_group = threading.Thread(target=dsg_module, args=(
                        False,  # DEV MODE
                        True,  # BYPASS
                        delay,  # DELAYS
                        "21307288",  # SWAP SKU  20268620
                        task_variant,  # VARIANT
                        all_proxies,  # PROXY LIST
                        task_run,  # TASK COUNT
                        all_profiles,  # PROFILES
                        prev_task_count,  # PREVIOUS TASK COUNT
                        success_webhook,  # SUCCESS WEBHOOK
                        decline_webhook,  # DECLINE WEBHOOK
                        start_stamp,  # START TIME STAMP
                        True  # DECODE VARIANT
                    )
                                                        )
                    start_task_group.start()
                    continue
                continue
            input()
            exit(1)


# Main menu

def main_menu():
    # os.system(clear_method)
    print(colors.BLUE + "Welcome to TetraAIO" + colors.END)

    root = question(name="Main Menu Base", message="MAIN MENU",
                    choices=["Tasks", "Proxies", "Profiles", "Settings", "Exit"], q_type='list')

    if root == "Tasks":

        menu_task_answer = question(name="Main Menu Task", message="TASK MENU",
                                    choices=["Start tasks", "Create task group", "Create tasks",
                                             "List task groups",
                                             "Remove task group", "Go back"], q_type='list')

        if menu_task_answer == "Create task group":
            os.system(clear_method)
            create_task_group()

        if menu_task_answer == "Create tasks":
            os.system(clear_method)
            create_task()

        if menu_task_answer == "List task groups":
            os.system(clear_method)
            list_task_group(raw=False)

        if menu_task_answer == "Start tasks":
            start_task()

        if menu_task_answer == "Remove task group":
            remove_task_group()

        if menu_task_answer == "Go back":
            os.system(clear_method)
            main_menu()

    if root == "Proxies":

        menu_proxy_answer = question(name="Main Menu Proxies", message="PROXY MENU",
                                     choices=["New proxy list", "List proxy lists", "Remove proxy list",
                                              "Go back"], q_type="list")

        if menu_proxy_answer == "New proxy list":
            os.system(clear_method)
            create_proxy_list()

        if menu_proxy_answer == "List proxy lists":
            os.system(clear_method)
            list_proxy_list(raw=False)

        if menu_proxy_answer == "Remove proxy list":
            os.system(clear_method)
            remove_proxy_list()

        if menu_proxy_answer == "Go back":
            os.system(clear_method)
            main_menu()

    if root == "Profiles":

        menu_profile_answer = question(name="Main Menu Profiles", message="PROFILES MENU",
                                       choices=["Create profile group", "Create profiles", "Remove profile group",
                                                "Go back"],
                                       q_type='list')

        if menu_profile_answer == "Create profile group":
            os.system(clear_method)
            create_profile_group()

        if menu_profile_answer == "Create profiles":
            os.system(clear_method)
            create_profile()

        if menu_profile_answer == "Remove profile group":
            os.system(clear_method)
            remove_profile_group()

        if menu_profile_answer == "Go back":
            os.system(clear_method)
            main_menu()

    if root == "Settings":

        menu_settings_answer = question(name="Main Menu Settings", message="SETTINGS MENU",
                                        choices=["Webhook", "Go back"], q_type='list')

        if menu_settings_answer == "Webhook":
            set_webhook()

        if menu_settings_answer == "Go back":
            os.system(clear_method)
            main_menu()

    if root == "Exit":
        os.system(clear_method)
        exit(1)
        os.system(clear_method)


# AUTH

def get_license(license_key):
    headers = {
        'Authorization': f'Bearer {api_key}'
    }

    req = requests.get(f'https://api.hyper.co/v4/licenses/{license_key}', headers=headers)
    if req.status_code == 200:
        return req.json()

    return None


def save_new_license():
    while True:
        # License not found
        license_key = input("Please enter your license: ")
        license_data = get_license(license_key)
        if license_data:
            if license_data.get('metadata') != {}:
                print('License is already in use on another machine!')
            else:
                print('Successfully authenticated. Saving new license...')
                environ(license_key)
                break
        else:
            print('License not found!')
            continue


def auth():
    environ(license_key=None)
    try:
        if path.exists(auth_file):
            with open(auth_file, "r") as auth_read:
                auth_load = json.load(auth_read)
                license_key = auth_load["license"]
                license_data = get_license(license_key)
                if license_data:
                    if license_data.get('metadata') != {}:
                        print('License is already in use on another machine!')
                        save_new_license()
                    else:
                        print('Successfully authenticated. License: %s' % license_key)
                        environ(license_key)
                        return license_key

                else:
                    print('License not found!')
                    save_new_license()
        else:
            save_new_license()
    except JSONDecodeError:
        save_new_license()


license_return = False
if __name__ == '__main__':
    Title.Update()
    os.system(clear_method)
    auth()
    rpc_start()
    main_menu()
