import requests
import pprint

API_KEY = "E9A74574EB2ADF749ABDA51ED61603F8"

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

#----------------------------------------#
sam_arr =       [SAM_ID, "Sam"]          #
                                         #
brayden_arr =   [BRAYDEN_ID, "Brayden"]  #
                                         #
angel_arr =     [ANGEL_ID, "Angel"]      #
                                         #
caitlin_arr =   [CAITLIN_ID, "Caitlin"]  #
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
}

def decodeNames(in_arr):
    out_arr = []
    error_arr = ["error"]
    for i in range(len(in_arr)):
        out_arr.append(0)
        try:
            out_arr[i] = decode_dict[in_arr[i]]
        except:
            error_arr.append(in_arr[i])
            return error_arr
        
    return out_arr

def LineAdjust(str_1,  str_2):
    i = 25 - len(str_1)

    for k in range(i):
        str_1 = str_1 + '-'
    
    str_1 = str_1 + str_2

    return str_1


# Takes in steam id and returns list of account statistics
def GetGameData(USER_STEAM_ID):
    url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={API_KEY}&steamid={USER_STEAM_ID}&format=json"
    response = requests.get(url)
    data = response.json()

    if response.status_code == 200:
        num_games = data["response"]["game_count"]
        total_playtime = 0
        max_time = 0
        max_time_id = 0

        num_low_bound  = 0   # Num games below 20 hours
        num_mid_bound  = 0   # Num games between 20 and 100 hours
        num_high_bound = 0   # Num games over 100 hours

        for game in data["response"]["games"]:
            game_playtime = game["playtime_forever"]
            total_playtime += game_playtime

            if game_playtime > max_time:
                max_time = game_playtime
                max_time_id = game["appid"]

            if game_playtime < (20 * 60):
                num_low_bound += 1
            elif game_playtime < (100 * 60):
                num_mid_bound += 1
            else:
                num_high_bound += 1

        total_hours = total_playtime // 60
        max_hours = max_time // 60

        try:
            max_time_name = game_dict[max_time_id]
        except:
            max_time_name = "ID: {}".format(max_time_id)

        avg_playtime = total_hours // num_games
        perc_low = round((num_low_bound / num_games) * 100, 2)
        perc_mid = round((num_mid_bound / num_games) * 100, 2)
        perc_high = round((num_high_bound / num_games) * 100, 2)

        return_list = [total_hours, max_time_name, max_hours, num_games, avg_playtime, perc_low, perc_mid, perc_high]

        return return_list

    else:
        print("Error: Could not retrieve data from Steam Web API.")
        error_list = []
        for i in range(8):
            error_list[i] = 0
        return error_list

def GetAccountData(id):
    url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={API_KEY}&steamid={id}&format=json"
    response = requests.get(url)
    return response.json()

def CompareGameTimeVariable(in_arr):
    json_arr = []
    for i in range(len(in_arr)):
        json_arr.append(GetAccountData(in_arr[i][0]))



    common_game_id = []
    account_appid_arrs = []
    account_playtime_dicts = []



    for i in range(len(in_arr)):

        data_array = []
        for game in json_arr[i]["response"]["games"]:
            data_array.append(game["appid"])
        account_appid_arrs.append(data_array)

        data_dict = {}
        for game in json_arr[i]["response"]["games"]:
            data_dict[game["appid"]] = game["playtime_forever"]
        account_playtime_dicts.append(data_dict)

    for i in range(len(account_appid_arrs[0])):
        curr_id = account_appid_arrs[0][i]

        checkNum = 1

        for acc in range(1, len(account_appid_arrs)):
            check = False

            id = 0
            while ((id < len(account_appid_arrs[acc])) and (check == False)):
                if account_appid_arrs[acc][id] == curr_id: check = True
                id += 1
        
            if check == True: checkNum += 1 
        
        if checkNum == len(account_appid_arrs): common_game_id.append(curr_id)

    output_array = []
    
    rows, cols = (len(common_game_id) + 1), (len(in_arr) + 1)


    for i in range(rows):
            col = []
            for j in range(cols):
                col.append(0)
            output_array.append(col)

    output_array[0][0] = ""

    for i in range(1, cols):
        output_array[0][i] = in_arr[i - 1][1]


    for i in range(1, rows):
            try:
                output_array[i][0] = game_dict[common_game_id[i - 1]]

            except:
                if common_game_id[i - 1] == 1818750: 
                    output_array[i][0] = "Multiversus"
                else:
                    output_array[i][0] = "AppID: {}".format(common_game_id[i - 1])

            
            for acc in range(len(in_arr)):
                try:
                    output_array[i][acc + 1] = (account_playtime_dicts[acc][common_game_id[i - 1]]) // 60
                except:
                    output_array[i][acc + 1] = "N/A"
    


    return output_array

def RunOverviewFetch(in_arr):
    SideLabelList = ["Account:", "Total Hours:", "Longest Played:", "Longest Played Time:", "Number of Games:", "Average Playtime:", "% Under 20 Hours:", "% Between 20 & 100:", "% Over 100 Hours:"]
    dataListArr= [SideLabelList]

    for i in range(len(in_arr)):

        tempDataList = GetGameData(in_arr[i][0])
        tempDataList.insert(0, in_arr[i][1])

        dataListArr.append(tempDataList)

    return dataListArr

def RunStatFetch(in_arr):
    out_string = ""
    barrier_string = "//--------------------Account-Overviews--------------------//\n"
    out_string = out_string + barrier_string

    SideLabelList = ["", "Total Hours:", "Longest Played:", "Longest Played Time:", "Number of Games:", "Average Playtime:", "% Under 20 Hours:", "% Between 20 & 100:", "% Over 100 Hours"]

    dataListArr = []

    for i in range(len(in_arr)):

        tempDataList = GetGameData(in_arr[i][0])
        tempDataList.insert(0, in_arr[i][1])

        dataListArr.append(tempDataList)

    finalString = ""

    for row in range(len(SideLabelList)):

        tempString = "{0:<27}".format(SideLabelList[row])

        for col in range(len(in_arr)):
            tempString = tempString + "{0:<13}".format(dataListArr[col][row])

        tempString = tempString + '\n'
        finalString = finalString + tempString

    out_string = out_string + finalString

 

    
    barrier_string = "//-----------------Game-By-Game-Comparison-----------------//\n"

    #barrier_space = ((27 + (13 * len(in_arr))) - 23)
    #barrier_string = "\n//{0:barrier_space}//".format("Game-By-Game-Comparison")
    #barrier_string.replace(' ', '-')


    out_string = out_string + barrier_string

    compare_array = CompareGameTimeVariable(in_arr)

    for i in range(len(compare_array)):
        row_str = "{0:<29}".format(compare_array[i][0])
        for col in range(1, len(compare_array[i])):
            row_str = row_str + "{0:<13}".format(compare_array[i][col])
        
        row_str = row_str + "\n"    
        out_string = out_string + row_str
    
    return(out_string)

