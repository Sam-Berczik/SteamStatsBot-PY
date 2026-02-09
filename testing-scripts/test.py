import requests
import pprint
import json
import yaml

OLDRIM_ID = 72850
SKYRIM_SE_ID = 489830

TERRARIA_ID = 105600
TMODLOADER_ID = 1281930

COMBO_GAME_ARR =    [
                    [OLDRIM_ID, SKYRIM_SE_ID],
                    [TERRARIA_ID, TMODLOADER_ID]
                    ]

with open("config.yaml", encoding="utf8") as config_file:
    config_data = yaml.safe_load(config_file)   

API_KEY = config_data.get("STEAM_API_KEY")



def CheckComboGame(in_appid):
        for outer_index in range(len(COMBO_GAME_ARR)):
            for inner_index in range(len(COMBO_GAME_ARR[outer_index])):
                if in_appid == COMBO_GAME_ARR[outer_index][inner_index]:
                    return True, outer_index, inner_index
        
        return False, 0, 0     


USER_STEAM_ID = 76561198213586256

url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={API_KEY}&steamid={USER_STEAM_ID}&format=json"
response = requests.get(url)
response = response.json()




index_arr = []                                                      

for outer_index in range(len(COMBO_GAME_ARR)):                   
    index_arr.append([])                                                        
    for inner_index in range(len(COMBO_GAME_ARR[outer_index])):  
        index_arr[outer_index].append(0)                                        

count = 0                                                                              # All games in the account are checked if they are a 
for game in response["response"]["games"]:                                             # combo game. If they are, the index of that game 
    test_id = game["appid"]                                                            # (it's position in the .json response) is saved in a 
    combo_flag, combo_type, combo_game = CheckComboGame(test_id)                       # slot in index_arr that matches the position of that game 
    #                                                                                  # in COMBO_GAME_ARR. I.E. if oldrim is found, it's position  
    if combo_flag:                                                                     # in the response will be saved in index_arr[0][0] becuase 
        index_arr[combo_type][combo_game] = count                                      # that is where oldrim's appid is in COMBO_GAME_ARR
    #                                                                                  #
    count = count + 1                                                                  #
for game_type in range(len(COMBO_GAME_ARR)):                                                             # For each game in COMBO_GAME_ARR the index found previously
    total_playtime = 0                                                                                   # and storerd in index_arr is used to put the sum of all the
    for game in range(len(COMBO_GAME_ARR[game_type])):                                                   # games in a type into the 'primary' game and then the 
        total_playtime += response["response"]["games"][index_arr[game_type][game]]["playtime_forever"]  # hour count and appid in the other games are set to 0
        #                                                                                                # 
        if game > 0:                                                                                     #
            response["response"]["games"].pop(index_arr[game_type][game])
               

    response["response"]["games"][index_arr[game_type][0]]["playtime_forever"] = total_playtime          



with open('test_acc_data.json', 'w', encoding='utf-8') as f:
    json.dump(response, f, ensure_ascii=False, indent=4)






