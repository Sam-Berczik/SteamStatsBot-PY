import requests
from pprint import pprint
import json

API_KEY = "5C6686690CC58E07A31D430F77DF2BCA"

NAME = "thecaitycat811"

acc_lookup_url = f"http://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/?key={API_KEY}&vanityurl={NAME}"
acc_lookup_response = requests.get(acc_lookup_url)
acc_loopup_data = acc_lookup_response.json()



with open('user_data.json', 'w', encoding='utf-8') as f:
    json.dump(acc_loopup_data, f, ensure_ascii=False, indent=4)

