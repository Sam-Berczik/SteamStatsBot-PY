import requests
import pprint
import json

API_KEY = "5C6686690CC58E07A31D430F77DF2BCA"
USER_STEAM_ID = 76561198213586256

url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={API_KEY}&steamid={USER_STEAM_ID}&format=json"
response = requests.get(url)
response = response.json()

'''
with open('data.json', 'w', encoding='utf-8') as f:
    json.dump(response, f, ensure_ascii=False, indent=4)
'''

min_count = response["response"]["games"]["appid"][72850]

hour_count = min_count // 60

print(hour_count)
