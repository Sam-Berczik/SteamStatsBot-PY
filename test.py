import requests
import pprint
import json

OLDRIM_ID = 72850
SKYRIM_SE_ID = 489830

COMBO_GAME_ARR = [OLDRIM_ID, SKYRIM_SE_ID]


def CheckComboGame(in_appid):

        for i in range(len(COMBO_GAME_ARR)):
            if in_appid == COMBO_GAME_ARR[i]:
                return True, i

        return False, 0


API_KEY = "5C6686690CC58E07A31D430F77DF2BCA"
USER_STEAM_ID = 76561198213586256

url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={API_KEY}&steamid={USER_STEAM_ID}&format=json"
response = requests.get(url)
response = response.json()

'''
with open('data.json', 'w', encoding='utf-8') as f:
    json.dump(response, f, ensure_ascii=False, indent=4)
'''


index_arr = [0, 0]

count = 0
for game in response["response"]["games"]:                                  # Goes through each game in account, finds the index in the "games"
    test_id = game["appid"]                                                 # array for each game that will be combined and stores them in the 
    combo_flag, combo_game_num = CheckComboGame(test_id)                    # index_arr. 
                                                                            # 
    if combo_flag:                                                          # Important to keep the order of games in index_arr matching that of 
        index_arr[combo_game_num] = count                                   # COMBO_GAME_ARRAY, I.E. index_arr[0] should be the index of the games array 
                                                                            # that you will find the info for the first game in COMBO_GAME_ARR:
    count = count + 1                                                       # oldrim_playtime = response["response"]["games"][index_arr[0]["playtime_forever"]

skyrim_playtime =  response["response"]["games"][index_arr[0]]["playtime_forever"]
skyrim_playtime += response["response"]["games"][index_arr[1]]["playtime_forever"]

response["response"]["games"][index_arr[0]]["playtime_forever"] = skyrim_playtime
response["response"]["games"][index_arr[1]]["appid"] = 0
response["response"]["games"][index_arr[1]]["playtime_forever"] = 0





