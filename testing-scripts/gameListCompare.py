import requests
import pprint
import json


game_list_Url = "https://api.steampowered.com/ISteamApps/GetAppList/v2/"
game_list_Response_0 = requests.get(game_list_Url)
game_list_Data_0 = game_list_Response_0.json()

game_list_Response_1 = requests.get(game_list_Url)
game_list_Data_1 = game_list_Response_1.json()



for game_0 in game_list_Data_0["applist"]["apps"]:
    test_id = game_0["appid"]
    found = False
    for game_1 in game_list_Data_1["applist"]["apps"]:
        if test_id == game_1["appid"]:
            found = True
    
    if not found:
        print(f"appid {test_id} not found in second call")

