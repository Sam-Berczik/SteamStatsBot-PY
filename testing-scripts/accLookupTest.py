import requests
import json
import yaml

with open("config.yaml", encoding="utf8") as config_file:
    config_data = yaml.safe_load(config_file)  

TEST_USER_STEAM_ID = 76561198213586256

url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={config_data.get('STEAM_API_KEY')}&steamid={TEST_USER_STEAM_ID}&format=json"
resp = requests.get(url, timeout=10)
resp.raise_for_status()
response = resp.json()

with open('user_data.json', 'w', encoding='utf-8') as f:
    json.dump(response, f, ensure_ascii=False, indent=4)