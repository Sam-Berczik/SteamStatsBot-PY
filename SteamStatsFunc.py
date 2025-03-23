import requests
from pprint import pprint

API_KEY = "5C6686690CC58E07A31D430F77DF2BCA"

# Makes an API call to get a list of all games on Steam
game_list_Url = "https://api.steampowered.com/ISteamApps/GetAppList/v2/"
game_list_Response = requests.get(game_list_Url)
game_list_Data = game_list_Response.json()

# Creates a dictionary that maps appids to game names
game_dict = {}
for game_list_Game in game_list_Data["applist"]["apps"]:
    game_dict[game_list_Game["appid"]] = game_list_Game["name"]




SAM_ID     = 76561198213586256 
BRAYDEN_ID = 76561198839100549
CAITLIN_ID = 76561198166588077
LOGAN_ID   = 76561198362236018
ANGEL_ID   = 76561199436110633
KYLEE_ID   = 76561199609680519

#----------------------------------------#
sam_arr      =  [SAM_ID, "Sam"]          #
#                                        #
brayden_arr  =  [BRAYDEN_ID, "Brayden"]  #
#                                        #
angel_arr    =  [ANGEL_ID, "Angel"]      #
#                                        #
caitlin_arr  =  [CAITLIN_ID, "Caitlin"]  #
#                                        #
kylee_arr    =  [KYLEE_ID, "Kylee"]      #
#----------------------------------------#

decode_dict = {
    'Sam'         : sam_arr,
    'sam'         : sam_arr,
    'Maz'         : sam_arr,
    'maz'         : sam_arr,
    'Maz99'       : sam_arr,
    'maz99'       : sam_arr,

    'Brayden'     : brayden_arr,
    'brayden'     : brayden_arr,
    'Bmonster'    : brayden_arr,
    'bmonster'    : brayden_arr,
    'Bmonster383' : brayden_arr,
    'bmonster383' : brayden_arr,

    'Angel'       : angel_arr,
    'angel'       : angel_arr,
    'angeldiblaz' : angel_arr,

    'Caitlin'     : caitlin_arr,
    'caitlin'     : caitlin_arr,
    'CaityCat'    : caitlin_arr,
    'caityCat'    : caitlin_arr,
    'Caitycat'    : caitlin_arr,
    'caitycat'    : caitlin_arr,
    'CaityCat811' : caitlin_arr,
    'caityCat811' : caitlin_arr,
    'Caitycat811' : caitlin_arr,
    'caitycat811' : caitlin_arr,

    'Kylee'       : kylee_arr,
    'kylee'       : kylee_arr,
    'Heme_B'      : kylee_arr,
    'heme_B'      : kylee_arr,
    'Heme_b'      : kylee_arr,
    'heme_b'      : kylee_arr
}

def decodeNames(in_arr):
    out_arr = []
    error_arr = ["error"]
    for i in range(len(in_arr)):
        out_arr.append(0)
        try:
            out_arr[i] = decode_dict[in_arr[i]]
        except:
            try:
                acc_lookup_url = f"http://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/?key={API_KEY}&vanityurl={in_arr[i]}"
                acc_lookup_response = requests.get(acc_lookup_url)
                acc_loopup_data = acc_lookup_response.json()

                acc_lookup_id = acc_loopup_data["response"]["steamid"]

                out_arr[i] = [acc_lookup_id, in_arr[i]]

                pprint(acc_loopup_data)
            except:    
                error_arr.append(in_arr[i])
                return error_arr
        
    return out_arr



