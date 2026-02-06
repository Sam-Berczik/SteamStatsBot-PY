import requests
import pprint
import json

game_list_Url = "https://api.steampowered.com/ISteamApps/GetAppList/v2/"
game_list_Response = requests.get(game_list_Url)
game_list_Data = game_list_Response.json()


with open('game_list.json', 'w', encoding='utf-8') as f:
    json.dump(game_list_Data, f, ensure_ascii=False, indent=4)