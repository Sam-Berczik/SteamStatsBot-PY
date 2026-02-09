import requests
import yaml
import json


with open("config.yaml", encoding="utf8") as config_file:
    config_data = yaml.safe_load(config_file)   


API_KEY = config_data.get('STEAM_API_KEY')


game_list_Url = f"https://api.steampowered.com/IStoreService/GetAppList/v2/?key={API_KEY}"
game_list_Response = requests.get(game_list_Url)
game_list_Data = game_list_Response.json()


with open('game_list.json', 'w', encoding='utf-8') as f:
    json.dump(game_list_Data, f, ensure_ascii=False, indent=4)

