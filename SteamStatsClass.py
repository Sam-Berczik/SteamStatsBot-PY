from multiprocessing.util import DEBUG
import requests
import discord
import json
import yaml
from pprint import pprint

with open("config.yaml", encoding="utf8") as config_file:
    config_data = yaml.safe_load(config_file)   


class SteamStatsCall:
    #-----------------------------STATIC-----------------------------------#
    API_KEY = config_data.get('STEAM_API_KEY')

    with open("game_list.json", encoding="utf8") as game_list_file:       # For some reason, when sending api requests to steam to get a list of all games, 
        game_list_Data = json.load(game_list_file)                        # the list steam returns will often not have all the  game in it. This has been  
#                                                                         # fixed by instead of making seperat call to steam each time the program is run, 
    # Creates a dictionary that maps appids to game names                 # I used GameListGen.py to makemany calls to steam, then compile together the 
    game_dict = {}                                                        # responses. Repeating this enough created a complete list of games, stored in 
    for game_list_Game in game_list_Data["applist"]["apps"]:              # game_list.json which is then read into the program and turned into a dictionary 
        game_dict[game_list_Game["appid"]] = game_list_Game["name"]       # for use.
    


    next_footer_id = 0

    EMBED_STAT_COLOR = int(config_data.get('EMBED_STAT_COLOR'), 16)    
    EMBED_INPUT_COLOR = int(config_data.get('EMBED_INPUT_COLOR'), 16)

    barrier_string_arr = [
                        "//--------------------Account-Overviews--------------------//",
                        "//-----------------Game-By-Game-Comparison-----------------//",
                        "//--------------------Most-Played-Games--------------------//"]

    OLDRIM_ID = 72850
    SKYRIM_SE_ID = 489830

    TERRARIA_ID = 105600
    TMODLOADER_ID = 1281930

    # Array contains arrays of games that will be combined when user enables game combination
    # First game in each array is the 'primary'. The playtime of the rest will be added to the first
    # To add more games to combine all you need to do is add more arrays inside COMBO_GAME_ARR
    COMBO_GAME_ARR =    [
                        [OLDRIM_ID, SKYRIM_SE_ID],
                        [TERRARIA_ID, TMODLOADER_ID]
                        ]

    #----------------------------------------------------------------------#


    #-----------------------------PRIVATE----------------------------------#

    # Function that checks if the appid given as an argument is a game that can be combined with other games (I.E. Terraria can be combined with TModLoader)
    # Returns True/False if game is a combo game, and gives the game's position in COMBO_GAME_ARR (gives 0 0 if false)
    def CheckComboGame(self, in_appid):
        for outer_index in range(len(SteamStatsCall.COMBO_GAME_ARR)):
            for inner_index in range(len(SteamStatsCall.COMBO_GAME_ARR[outer_index])):
                if in_appid == SteamStatsCall.COMBO_GAME_ARR[outer_index][inner_index]:
                    return True, outer_index, inner_index
        
        return False, 0, 0     

    # Function that returns .json with data returned from a call to steam's api. Used in the all fetch functions
    def GetAccountData(self, USER_STEAM_ID):
        url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={SteamStatsCall.API_KEY}&steamid={USER_STEAM_ID}&format=json"
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            response = resp.json()
        except Exception as e:
            raise RuntimeError(f"Failed to fetch account data for {USER_STEAM_ID}, Response: {resp.text}") from e

        try:
            # If user has selected game combination, combine flag will be true and this will run
            if self.combine_flag:
                index_arr = []                                                                  # index_arr is initilized as a 2d array with the same size in  
                to_be_removed = []
                #                                                                               # each array as COMBO_GAME_ARR. It is filled with 0's in each slot
                for outer_index in range(len(SteamStatsCall.COMBO_GAME_ARR)):                   #
                    index_arr.append([])                                                        #
                    for inner_index in range(len(SteamStatsCall.COMBO_GAME_ARR[outer_index])):  #
                        index_arr[outer_index].append(0)                                        #

                count = 0                                                                              # All games in the account are checked if they are a 
                for game in response["response"]["games"]:                                             # combo game. If they are, the index of that game 
                    test_id = game["appid"]                                                            # (it's position in the .json response) is saved in a 
                    
                    combo_flag, combo_type, combo_game = self.CheckComboGame(test_id)                  # slot in index_arr that matches the position of that game 
                    #                                                                                  # in COMBO_GAME_ARR. I.E. if oldrim is found, it's position  
                    if combo_flag:                                                                     # in the response will be saved in index_arr[0][0] becuase 
                        index_arr[combo_type][combo_game] = count                                      # that is where oldrim's appid is in COMBO_GAME_ARR
                        if combo_game > 0: to_be_removed.append(count)
                    #                                                                                  #
                    count = count + 1                                                                  #
               
                for game_type in range(len(SteamStatsCall.COMBO_GAME_ARR)):                                              # For each game in COMBO_GAME_ARR the index 
                    total_playtime = 0                                                                                   # found previously and storerd in index_arr 
                    for game in range(len(SteamStatsCall.COMBO_GAME_ARR[game_type])):                                    # is used to put the sum of all the games 
                        total_playtime += response["response"]["games"][index_arr[game_type][game]]["playtime_forever"]  # in a type into the 'primary' game
                        #                                                                                                #
                    response["response"]["games"][index_arr[game_type][0]]["playtime_forever"] = total_playtime          #

                for i in range(len(to_be_removed)):
                    response["response"]["games"].pop(to_be_removed[i] - i)
        
        # If an error is encountered while trying to combine games this error is printed to console, 
        # and the unedited (or partially edited depending on when the error occurs) version is returned
        except:
                print("Error in game combo")


        return response

    # Takes in a steam user id and returns a list of statistics
    def GetGameData(self, USER_STEAM_ID):
        data = self.GetAccountData(USER_STEAM_ID)

        num_games = data["response"]["game_count"]          # Grabs game_count from .json data response

        total_playtime = 0   # Creates empty variables for later use
        max_time = 0         #
        max_time_id = 0      #

        num_low_bound  = 0   # Num games below 20 hours
        num_mid_bound  = 0   # Num games between 20 and 100 hours
        num_high_bound = 0   # Num games over 100 hours

        for game in data["response"]["games"]:             # For loop goes through each game in the account
            game_playtime = game["playtime_forever"]       # Grabs game playtime, assigns to game_playtime for that for loop iteration (game_playtime is in minutes)
            total_playtime += game_playtime                # Adds each game playtime to total_playtime 
#                                                          #
            if game_playtime > max_time:                   # Finds longest played game on account by compareing the current game_playtime to the max_time variable
                max_time = game_playtime                   # if current game_playtime is higher, max_time is reassigned to game_playtime, and max_time_id is reassigned
                max_time_id = game["appid"]                # to current game's appid (Unique id steam assigns to games to identify them)
#                                                          #
            if game_playtime < (20 * 60):                  # Adds up how many games are below 20 hours, between 20 and 100 hours, and above 100 hours
                num_low_bound += 1                         # Game_playtime is in minutes, so 20 and 100 are multiplied by 60 to compare
            elif game_playtime < (100 * 60):               #
                num_mid_bound += 1                         #
            else:                                          #
                num_high_bound += 1                        #

        total_hours = total_playtime // 60  # The time stats are divided by 60 to convert them to hours
        max_hours = max_time // 60          # double slash rounds to whole number

        try:                                                          # Max_time_name is made by looking up the max_time_id in the game_dict created above
            max_time_name = SteamStatsCall.game_dict[max_time_id]     #
        except:                                                       # There is often problems with the request sent to steam not actually returning all the games for some reason,
            max_time_name = f"ID: {max_time_id}"                      # the try-except statement is used so that if an appid isn't in the dictionary, it will display the appid instead

        avg_playtime = total_hours // num_games                   # Calculates average playtime, rounded to whole number
        perc_low = str(round((num_low_bound / num_games) * 100, 2)) + "%"    # Calculates percenteges of games below 20 hours, between 20 and 100 hours, and above 100 hours
        perc_mid = str(round((num_mid_bound / num_games) * 100, 2)) + "%"    #
        perc_high = str(round((num_high_bound / num_games) * 100, 2)) + "%"  #

        return_list = [total_hours, max_time_name, max_hours, num_games, avg_playtime, perc_low, perc_mid, perc_high]  # Creates list to return with all stats calculated, make sure any additions or reordering is also done 
#                                                                                                                      # on the SideLabelList variable in the RunOverviewFetch function
        return return_list

    # Runs all the neccesary logic to calculate the overview data, returns 2d array with formated data
    def RunOverviewFetch(self):

        SideLabelList = ["Account:", "Total Hours:", "Longest Played:", "Longest Played Time:", "Number of Games:", "Average Playtime:", "% Under 20 Hours:", "% Between 20 & 100:", "% Over 100 Hours:"]  # List containing the names of all the stats that is calculated in the overview
        dataListArr= [SideLabelList]    # Creates dataListArr with the SideLabelList array in the first position                                                                                           # if changed make sure that return_list in GetGameData is also adjusted                             

        for i in range(len(self.in_arr)):   # Repeats as many times as there are names in the input array

            tempDataList = self.GetGameData(self.in_arr[i][0])  # Assigns the tempDataList array to the list of stats returned by GetGameData, sends the steam user id of each account in the in_arr
            tempDataList.insert(0, self.in_arr[i][1])  # Adds the name of the user to the begining of the tempDataList

            dataListArr.append(tempDataList)   # Adds the tempDataList to dataListArr
    
        return dataListArr

    # Runs all the neccesary logic to calculate the comparison data, returns 2d array with formated data
    def RunCompareFetch(self):
        json_arr = []                             
        for i in range(len(self.in_arr)):                            # Gets .json data for each account in the in_arr
            json_arr.append(self.GetAccountData(self.in_arr[i][0]))  # Adds each .json into the json_arr array


        common_game_id = []             # Will hold list of appids corresponding to games that all the accounts have.
        account_appid_arrs = []         # Will hold list of lists of games each individual account has. 
        account_playtime_dicts = []     # Will hold list of dictionaries maping appid to playtime for each individual account.



        for i in range(len(self.in_arr)):          # Repeats for every account being currently looked at

            data_array = []                                  # Creates an array that has a list of all the games in the account
            for game in json_arr[i]["response"]["games"]:    #
                data_array.append(game["appid"])             #

            account_appid_arrs.append(data_array)        # Appends the new array to the account_appid_arrs that stores all the lists of appids for each account


            data_dict = {}
            for game in json_arr[i]["response"]["games"]:                # Creates a dictionary that maps appid's to playtime for that account, i.e. creates a dictionary where you     
                data_dict[game["appid"]] = game["playtime_forever"]      # where you can input an appid and get the account's playtime in that game for every game the account has

            account_playtime_dicts.append(data_dict)     # Appends the new dictionary to the account_playtime_dicts that stores all the appid - playtime dicitonarys for each account in the call


        
        for i in range(len(account_appid_arrs[0])):                                 # This for loop fills common_game_id with appid's of games that all of the accounts have
            curr_id = account_appid_arrs[0][i]                                      # The loop iterates through all of the games in the first account_appid_arrs array, i.e. 
#                                                                                   # the games that the first account owns. It then goes through each account's list of appids 
            checkNum = 1                                                            # and checks for curr_id. If it finds curr_id in that account's appid list, then 1 is added to checkNum
#                                                                                   # If checkNum is equal to the number of accounts in the call, i.e. curr_id was found in all of the accounts,
            for acc in range(1, len(account_appid_arrs)):                           # then curr_id is added to common_game_id
                check = False                                                       #
#                                                                                   #
                id = 0                                                              #
                while ((id < len(account_appid_arrs[acc])) and (check == False)):   #
                    if account_appid_arrs[acc][id] == curr_id: check = True         #
                    id += 1                                                         #
#                                                                                   #
                if check == True: checkNum += 1                                     #
#                                                                                   #
            if checkNum == len(account_appid_arrs): common_game_id.append(curr_id)  #
        
        output_array = []   # Creates array that will be filled with GbGC output
        
        cols, rows = (len(self.in_arr) + 1, len(common_game_id) + 1)     # Sets rows to then number of games that the accounts have in common, plus a space for labels
#                                                                        # Sets cols to the number of accounts, plus a space for labels

        for i in range(cols):                  # Fills the output_array with zeros in all the slots that will be used
                row = []                       #
                for j in range(rows):          #
                    row.append(0)              #
                output_array.append(row)       #

        
        output_array[0][0] = "Game"     # Top left slot filled with empty string 


        for col in range(1, cols):                         # Fills 1st (top) row with account names
            output_array[col][0] = self.in_arr[col - 1][1]   #


        
        for i in range(1, rows):                                                                                 # Repeats for all rows (i.e. the length of common_game_id). Starts at 1 becuase we already did the first row  
                try:                                                                                             # above. Inserts name of game in first coloumn of row. Name inserstion in try-except structrue becuase of reasons
                    output_array[0][i] = SteamStatsCall.game_dict[common_game_id[i - 1]]                         # explained on line 14. i - 1 is inputed into common_game_id beacuase we start at 1 to skip the top label row.
                    #                                                                                            #
                except:                                                                                          # Multiversus is a common one to not be given by steam, if statement added to manually insert name
                    #                                                                                            #
                    if common_game_id[i - 1] == 1818750:                                                         #
                        output_array[0][i] = "Multiversus"                                                       #
                    else:                                                                                        #
                        output_array[0][i] = "AppID: {}".format(common_game_id[i - 1])                           # If appid is not found in game_dict, the id is added in the form "AppID : <appid>"
                #                                                                                                #
                self.compare_char_num = self.compare_char_num + len(output_array[0][i])                          #
                #                                                                                                #                
                for acc in range(len(self.in_arr)):                                                              # For loop runs through remaining columns of array (i.e. the columns under each account name)
                    try:                                                                                         # inserts hour count that corresponds to the name of the game and the account.
                        output_array[acc + 1][i] = (account_playtime_dicts[acc][common_game_id[i - 1]]) // 60    #
                    except:                                                                                      #
                        output_array[acc + 1][i] = "N/A"                                                         #
        
        
        
        return output_array

    # FIXME: Change to update existing most_played_arr instead of returning array (Better allign with OOP)
    # Runs all the neccesary logic to calculate the most played games data, returns 2d array with formated data
    def RunMostPlayedFetch(self):
        num_col_arr = ["Number:"]
        return_arr = []

        for i in range(self.MPGL_NUM):
            num_col_arr.append(f"{i + 1}:")

        return_arr.append(num_col_arr)

        for user in range(len(self.in_arr)):                                                                                                              
            data = self.GetAccountData(self.in_arr[user][0])

            max_time = 0
            max_time_id = 0

            for game in data["response"]["games"]:             # For loop goes through each game in the account
                game_playtime = game["playtime_forever"]       # Grabs game playtime, assigns to game_playtime for that for loop iteration (game_playtime is in minutes)

                if game_playtime > max_time:                   # Finds longest played game on account by compareing the current game_playtime to the max_time variable
                    max_time = game_playtime                   # if current game_playtime is higher, max_time is reassigned to game_playtime, and max_time_id is reassigned
                    max_time_id = game["appid"]                # to current game's appid (Unique id steam assigns to games to identify them)

            try:                                                          # Max_time_name is made by looking up the max_time_id in the game_dict created above
                max_time_name = SteamStatsCall.game_dict[max_time_id]     #
            except:                                                       # There is often problems with the request sent to steam not actually returning all the games for some reason,
                max_time_name = f"ID: {max_time_id}" 


            top_games_by_playtime = [[max_time, max_time_name]]

            for i in range(self.MPGL_NUM - 1):
                local_max_time = 0
                local_max_time_id = 0

                for game in data["response"]["games"]:
                    game_playtime = game["playtime_forever"]

                    if game_playtime < top_games_by_playtime[(len(top_games_by_playtime) - 1)][0]:

                        if game_playtime >= local_max_time:

                            local_max_time = game_playtime
                            local_max_time_id = game["appid"]

                if local_max_time_id == 489830:
                    local_max_name = "Skyrim SE"
                else:
                    try:
                        local_max_name = SteamStatsCall.game_dict[local_max_time_id]
                    except:
                        local_max_name = f"ID: {local_max_time_id}"
                    

                top_games_by_playtime.append([local_max_time, local_max_name])

            MPGL_user_arr = [self.in_arr[user][1]]

            for i in range(self.MPGL_NUM):
                MPGL_user_arr.append(f"{top_games_by_playtime[i][1]}; {(top_games_by_playtime[i][0]) // 60}")

            return_arr.append(MPGL_user_arr)

        return return_arr

    # Fills all embeds with stats stored in section_arr
    def fillAllEmbedArr(self):
        
        num_pages = 1                                               # Determines how many pages are needed based on how many accounts are being analyzed
        if len(self.in_arr) > 1: num_pages = len(self.in_arr) - 1   #

        # Repeats for each section (Overview, GbGC, MPGL)
        for section in range(len(self.section_arr)):  
            
            # Array for storing all the pages for each section, each array gets appnded to pages_arr (Class var)
            section_pages_arr = []
            
            # Run if only 1 account is being analyzed
            if len(self.in_arr) == 1:
                embedVar = discord.Embed(title="", description="", color=SteamStatsCall.EMBED_STAT_COLOR)  # Creates intitial embed var and sets barrier text, footer, and color
                embedVar.set_footer(text=self.footer_str)    
                embedVar.add_field(name=SteamStatsCall.barrier_string_arr[section], value="", inline=False)

                # Pulls data from the section_arr and adds each column as a seperate field. This is run 
                # if and only if there is 1 account being analyzed, so we know how many colomns areneeded
                for col in range(2):
                    col_string = ""
                    for row in range(1, len(self.section_arr[section][0])):
                        col_string = col_string + str(self.section_arr[section][col][row])
                        col_string = col_string + "\n"
                    embedVar.add_field(name=self.section_arr[section][col][0], value=col_string, inline=True)

                # Embed is added to section arr
                section_pages_arr.append(embedVar) 

            # Run if there is more than 1 account being analyzed
            else:
                for pages in range(1, num_pages + 1):
                    embedVar = discord.Embed(title="", description="", color=SteamStatsCall.EMBED_STAT_COLOR)
                    embedVar.set_footer(text=self.footer_str)    
                    embedVar.add_field(name=SteamStatsCall.barrier_string_arr[section], value="", inline=False)

                    col_string = ""
                    for row in range(1, len(self.section_arr[section][0])):
                        col_string = col_string + str(self.section_arr[section][0][row])
                        col_string = col_string + "\n"
                    embedVar.add_field(name=self.section_arr[section][0][0], value=col_string, inline=True)

                    for col in range(pages, pages + 2):
                        col_string = ""
                        for row in range(1, len(self.section_arr[section][0])):
                            col_string = col_string + str(self.section_arr[section][col][row])
                            col_string = col_string + "\n"

                        embedVar.add_field(name=self.section_arr[section][col][0], value=col_string, inline=True)
                
                    section_pages_arr.append(embedVar)

            self.pages_arr.append(section_pages_arr)

    # Sets the curr_pages array to the pages current pages based on the curr_page_num. Called on initilization and whenever 
    # an arrow reaction is addded to the discord message.
    def updateCurrPage(self):
        self.curr_pages = []
        for i in range(len(self.pages_arr)):
            self.curr_pages.append(self.pages_arr[i][self.curr_page_num])

    #----------------------------------------------------------------------#


    #-----------------------------PUBLIC-----------------------------------#
   
    # Called on right arrow reaction, addes one to the over_curr_page_num if it is not already at the max, runs updateCurrPage
    def PageRight(self):
        if self.curr_page_num < len(self.pages_arr[0]) - 1:
            self.curr_page_num = self.curr_page_num + 1
            self.updateCurrPage()

    # Called on left arrow reaction, subtracts one from the over_curr_page_num if it is not already at zero, runs updateCurrPage
    def PageLeft(self):
        if self.curr_page_num > 0:
            self.curr_page_num = self.curr_page_num - 1
            self.updateCurrPage()
    
    # Initilization function, does a lot
    def __init__(self, in_arr = list, MPGL_NUM = int, combine_flag = bool, DEBUG = False):
        self.in_arr = in_arr                             # Saves in_arr (has acc names & ids) as its own variable
        self.MPGL_NUM = MPGL_NUM                         # Saves MPGL_NUM (how many games in the Most played section) as its own variable
        self.combine_flag = combine_flag                 # Saves combine_flag (wether or not to combine like games) as its own variable

        self.DEBUG = DEBUG

        self.footer_id = SteamStatsCall.next_footer_id   # Saves it's footer_id from the class var next_footer_id
        SteamStatsCall.next_footer_id += 1               # Adds one to the class var next_footer_id

        self.footer_str = f"Stat Call ID: {self.footer_id}" # Variable used for stat call block footers, important for page switch logic in the bot file

        self.curr_page_num = 0 # Keeps track of current page number, common for all sections

        self.pages_arr = [] # 2D array that keeps all pages for all sections

        self.compare_char_num = 0   # Mostly for debuging currently, leaving in becuase it may be used for a future update that can create multiple 
                                    # spill-over embeds for the GbGC section if it detects it going over the char limit for fields

        self.curr_pages = []  # Holds the embeds for the current pages

        # FIXME If you wanna be pedantic, this violates object oriented programming, could fix to have the RunOverviewFetch and
        #       RunCompareFetch update the extisting overview_arr and compare_arr instead of returning an array to them.
        self.overview_arr = self.RunOverviewFetch()       # Makes API call to steam, calculates stats, and returns data to overview_arr
        self.compare_arr = self.RunCompareFetch()         # Makes API call to steam, finds common games, returns array with common games and hour counts to compare_arr
        self.most_played_arr = self.RunMostPlayedFetch()  # Makes API call to steam, gets list of most played games, returns array with most strings of most played games for each account

        self.section_arr = [self.overview_arr, self.compare_arr, self.most_played_arr]  # Puts all info from the fetch functions into 1 array for processing

        self.fillAllEmbedArr() # Takes infor from section_arr and puts it into several different embeds split across as many pages as needed

        self.updateCurrPage()             # Calls updateCurrPage to fill curr_pages with the initial pages for all sections

    #----------------------------------------------------------------------#
