import requests
import discord
import pprint

class SteamStatsCall:
    #-----------------------------STATIC-----------------------------------#
    API_KEY = "5C6686690CC58E07A31D430F77DF2BCA"

    # Makes an API call to get a list of all games on Steam
    game_list_Url = "https://api.steampowered.com/ISteamApps/GetAppList/v2/"
    game_list_Response = requests.get(game_list_Url)
    game_list_Data = game_list_Response.json()

    # Creates a dictionary that maps appids to game names
    # FIXME: Ongoing issue with the request to steam not actually returning all games in it, causing issues when trying to look up appids
    #        I think this is an issue on steam's end but I am unsure. Its recomended that you use a try-except statement whenever 
    #        looking up a game name in the dictionary
    game_dict = {}
    for game_list_Game in game_list_Data["applist"]["apps"]:
        game_dict[game_list_Game["appid"]] = game_list_Game["name"]   

    next_footer_id = 0
    #----------------------------------------------------------------------#


    #-----------------------------PRIVATE----------------------------------#
    # Takes in a steam user id and returns a list of statistics
    def GetGameData(self, USER_STEAM_ID):
        url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={SteamStatsCall.API_KEY}&steamid={USER_STEAM_ID}&format=json"    # Makes request to steam for account data, convertes it to .json format for easier manipulation
        response = requests.get(url)                                                                                                                 #
        data = response.json()                                                                                                                       #

        if response.status_code == 200:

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
#                                                              #
                if game_playtime > max_time:                   # Finds longest played game on account by compareing the current game_playtime to the max_time variable
                    max_time = game_playtime                   # if current game_playtime is higher, max_time is reassigned to game_playtime, and max_time_id is reassigned
                    max_time_id = game["appid"]                # to current game's appid (Unique id steam assigns to games to identify them)
#                                                              #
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
            perc_low = round((num_low_bound / num_games) * 100, 2)    # Calculates percenteges of games below 20 hours, between 20 and 100 hours, and above 100 hours
            perc_mid = round((num_mid_bound / num_games) * 100, 2)    #
            perc_high = round((num_high_bound / num_games) * 100, 2)  #

            return_list = [total_hours, max_time_name, max_hours, num_games, avg_playtime, perc_low, perc_mid, perc_high]  # Creates list to return with all stats calculated, make sure any additions or reordering is also done 
#                                                                                                                          # on the SideLabelList variable in the RunOverviewFetch function
            return return_list

    # Function that returns .json with data returned from a call to steam's api. Used in the RunCompareFetch function
    def GetAccountData(self, USER_STEAM_ID):
        url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={SteamStatsCall.API_KEY}&steamid={USER_STEAM_ID}&format=json"
        response = requests.get(url)
        return response.json()

    # FIXME: Change to update existing overview_arr instead of returning array
    # Runs all the neccesary logic to calculate the overview data, returns 2d array with data
    def RunOverviewFetch(self):
        SideLabelList = ["Account:", "Total Hours:", "Longest Played:", "Longest Played Time:", "Number of Games:", "Average Playtime:", "% Under 20 Hours:", "% Between 20 & 100:", "% Over 100 Hours:"]  # List containing the names of all the stats that is calculated in the overview
        dataListArr= [SideLabelList]    # Creates dataListArr with the SideLabelList array in the first position                                                                                           # if changed make sure that return_list in GetGameData is also adjusted                             

        for i in range(len(self.in_arr)):   # Repeats as many times as there are names in the input array

            tempDataList = self.GetGameData(self.in_arr[i][0])  # Assigns the tempDataList array to the list of stats returned by GetGameData, sends the steam user id of each account in the in_arr
            tempDataList.insert(0, self.in_arr[i][1])  # Adds the name of the user to the begining of the tempDataList

            dataListArr.append(tempDataList)   # Adds the tempDataList to dataListArr
    
        return dataListArr

    # FIXME: Change to update existing compare_arr instead of returning array
    # Runs all the neccesary logic to calculate the comparison data, returns 2d array with data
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
        
        rows, cols = (len(common_game_id) + 1), (len(self.in_arr) + 1)   # Sets rows to then number of games that the accounts have in common, plus a space for labels
#                                                                        # Sets cols to the number of accounts, plus a space for labels

        for i in range(rows):                  # Fills the output_array with zeros in all the slots that will be used
                col = []                       #
                for j in range(cols):          #
                    col.append(0)              #
                output_array.append(col)       #

        output_array[0][0] = "Game"     # Top left slot filled with empty string 

        for i in range(1, cols):                         # Fills 1st (top) row with account names
            output_array[0][i] = self.in_arr[i - 1][1]   #



        for i in range(1, rows):                                                                                 # Repeats for all rows (i.e. the length of common_game_id). Starts at 1 becuase we already did the first row  
                try:                                                                                             # above. Inserts name of game in first coloumn of row. Name inserstion in try-except structrue becuase of reasons
                    output_array[i][0] = SteamStatsCall.game_dict[common_game_id[i - 1]]                         # explained on line 14. i - 1 is inputed into common_game_id beacuase we start at 1 to skip the top label row.
#                                                                                                                #
                except:                                                                                          # Multiversus is a common one to not be given by steam, if statement added to manually insert name
                    if common_game_id[i - 1] == 1818750:                                                         #
                        output_array[i][0] = "Multiversus"                                                       #
                    else:                                                                                        #
                        output_array[i][0] = "AppID: {}".format(common_game_id[i - 1])                           # If appid is not found in game_dict, the id is added in the form "AppID : <appid>"
#                                                                                                                #
                self.compare_char_num = self.compare_char_num + len(output_array[i][0])                          #
#                                                                                                                #                
                for acc in range(len(self.in_arr)):                                                              # For loop runs through remaining columns of array (i.e. the columns under each account name)
                    try:                                                                                         # inserts hour count that corresponds to the name of the game and the account.
                        output_array[i][acc + 1] = (account_playtime_dicts[acc][common_game_id[i - 1]]) // 60    #
                    except:                                                                                      #
                        output_array[i][acc + 1] = "N/A"                                                         #
        


        return output_array

    # Unused, Creates first page for overview embed. Logic changed to create all pages at the begining instead of creating them whenever
    # page is switched.
    def createInitialEmbed(self):
        embedVar = discord.Embed(title="", description="", color=0x0099FF)
        embedVar.set_footer(text=f"Call ID: {self.footer_id}")
          
        barrier_string = "//--------------------Account-Overviews--------------------//"
        embedVar.add_field(name=barrier_string, value="", inline=False)
                
        for col in range(len(self.in_arr) + 1):
            col_string = ""
            for row in range(1, len(self.overview_arr[0])):
                col_string = col_string + str(self.overview_arr[col][row])
                col_string = col_string + "\n"

            embedVar.add_field(name=self.overview_arr[col][0], value=col_string, inline=True)

        return embedVar
    
    # Creates embeds for all pages for the overview section, pulls data from overview_arr
    def fillOverviewEmbedArr(self):
        barrier_string = "//--------------------Account-Overviews--------------------//"
        
        num_pages = 1
        if len(self.in_arr) > 1: num_pages = len(self.in_arr) - 1
        
        if len(self.in_arr) == 1:
            embedVar = discord.Embed(title="", description="", color=0x0099FF)
            embedVar.set_footer(text=f"Call ID: {self.footer_id}")    
            embedVar.add_field(name=barrier_string, value="", inline=False)

            # Creates lable coloumn field that should be on every page
            for col in range(2):
                col_string = ""
                for row in range(1, len(self.overview_arr[0])):
                    col_string = col_string + str(self.overview_arr[col][row])
                    col_string = col_string + "\n"
                embedVar.add_field(name=self.overview_arr[col][0], value=col_string, inline=True)

            self.page_arr_over.append(embedVar)
        else:
            for pages in range(1, num_pages + 1):

                embedVar = discord.Embed(title="", description="", color=0x0099FF)
                embedVar.set_footer(text=f"Call ID: {self.footer_id}")    
                embedVar.add_field(name=barrier_string, value="", inline=False)
                
                # Creates lable coloumn field that should be on every page
                col_string = ""
                for row in range(1, len(self.overview_arr[0])):
                    col_string = col_string + str(self.overview_arr[0][row])
                    col_string = col_string + "\n"
                embedVar.add_field(name=self.overview_arr[0][0], value=col_string, inline=True)


    
                for col in range(pages, pages + 2):
                    col_string = ""
                    for row in range(1, len(self.overview_arr[0])):
                        col_string = col_string + str(self.overview_arr[col][row])
                        col_string = col_string + "\n"

                    embedVar.add_field(name=self.overview_arr[col][0], value=col_string, inline=True)
                
                self.page_arr_over.append(embedVar)

    # Creates embeds for all pages for the GbGC section, pulls data from compare_arr
    def fillGameComparisonEmbeds(self):
        barrier_string = "//---------------Game-By-Game-Comparison---------------//"


        num_pages = 1
        if len(self.in_arr) > 1: num_pages = len(self.in_arr) - 1

        if (len(self.in_arr) == 1):
            embedVar = discord.Embed(title="", description="", color=0x0099FF)
            embedVar.set_footer(text=f"Call ID: {self.footer_id}")    
            embedVar.add_field(name=barrier_string, value="", inline=False)  

            for col in range(0, 2):
                col_string = ""
                for row in range(1, len(self.compare_arr)):
                    col_string = col_string + str(self.compare_arr[row][col])
                    col_string = col_string + "\n"
                
                embedVar.add_field(name=self.compare_arr[0][col], value=col_string, inline=True)
            
            self.page_arr_GbGC.append(embedVar)

        else: 
            for pages in range(1, num_pages + 1):
                embedVar = embedVar = discord.Embed(title="", description="", color=0x0099FF)
                embedVar.set_footer(text=f"Call ID: {self.footer_id}")  
                embedVar.add_field(name=barrier_string, value="", inline=False)

                # Creates lable coloumn field that should be on every page
                col_string = ""
                for row in range(1, len(self.compare_arr)):
                    col_string = col_string + str(self.compare_arr[row][0])
                    col_string = col_string + "\n"
                embedVar.add_field(name=self.compare_arr[0][0], value=col_string, inline=True)


                for col in range(pages, pages + 2):
                    col_string = ""
                    for row in range (1, len(self.compare_arr)):
                        col_string = col_string + str(self.compare_arr[row][col])
                        col_string = col_string + "\n"
                    embedVar.add_field(name=self.compare_arr[0][col], value=col_string, inline=True)

                self.page_arr_GbGC.append(embedVar)

    # Sets the curr_pages array to the pages current pages based on the curr_page_num. Called on initilization and whenever 
    # an arrow reaction is addded to the discord message.
    def updateCurrPage(self): 
        self.curr_pages = [self.page_arr_over[self.over_curr_page_num], self.page_arr_GbGC[self.over_curr_page_num]] 

    #----------------------------------------------------------------------#


    #-----------------------------PUBLIC-----------------------------------#
    
    # Unused returns overview_arr and compare_arr in a string. Could be used to send a txt file in addition to the embeds,
    # undecided if that would be better
    def RunFullStrFetch(self):
        out_string = ""
        barrier_string = "//--------------------Account-Overviews--------------------//\n"
        out_string = out_string + barrier_string


        for row in range(len(self.overview_arr[0])):

            tempString = "{0:<27}".format(self.overview_arr[0][row])

            for col in range(1, len(self.in_arr)):
                tempString = tempString + "{0:<13}".format(self.overview_arr[col][row])

            tempString = tempString + '\n'
            out_string = out_string + tempString

        
        barrier_string = "//-----------------Game-By-Game-Comparison-----------------//\n"
        out_string = out_string + barrier_string


        for i in range(len(self.compare_arr)):
            row_str = "{0:<29}".format(self.compare_arr[i][0])
            for col in range(1, len(self.compare_arr[i])):
                row_str = row_str + "{0:<13}".format(self.compare_arr[i][col])
            
            row_str = row_str + "\n"    
            out_string = out_string + row_str
        

        return(out_string)
    
    # FIXME: Rename to represent it being used for both overview and GbGC
    # Called on right arrow reaction, addes one to the over_curr_page_num if it is not already at the max, runs updateCurrPage
    def overPageRight(self):
        if self.over_curr_page_num < len(self.page_arr_over) - 1:
            self.over_curr_page_num = self.over_curr_page_num + 1
            self.updateCurrPage()

    # FIXME: Rename to represent it being used for both overview and GbGC
    # Called on left arrow reaction, subtracts one from the over_curr_page_num if it is not already at zero, runs updateCurrPage
    def overPageLeft(self):
        if self.over_curr_page_num > 0:
            self.over_curr_page_num = self.over_curr_page_num - 1
            self.updateCurrPage()
    
    # Initilization function, does a lot
    def __init__(self, in_arr = list):
        self.in_arr = in_arr                             # Saves in_arr (has acc names & ids) as its own variable
        self.footer_id = SteamStatsCall.next_footer_id   # Saves it's footer_id from the class var next_footer_id
        SteamStatsCall.next_footer_id += 1               # Adds one to the class var next_footer_id

        # FIXME Remove unused GbGC_curr_page_num and rename over_curr_page_num to represent it being used for both overview  
        #       and GbGC, should be simple but the program stopped working when I tried to do it last night so who knows.
        self.over_curr_page_num = 0    # Current page number, used for both overview and GbGC sections
        self.GbGC_curr_page_num = 0    # Unused, leaving in as reminder to do fixme

        self.page_arr_over = []  # Array that holds the differnt pages (embeds) for the overview section
        self.page_arr_GbGC = []  # Array that holds the differnt pages (embeds) for the GbGC section

        self.compare_char_num = 0    # Mostly for debuging currently, leaving in becuase it may be used for a future update that can create multiple 
                                     # spill-over embeds for the GbGC section if it detects it going over the char limit for fields

        self.curr_pages = []  # Holds the embeds for the current pages
        
        # FIXME If you wanna be pedantic, this violates object oriented programming, could fix to have the RunOverviewFetch and
        #       RunCompareFetch update the extisting overview_arr and compare_arr instead of returning an array to them.
        self.overview_arr = self.RunOverviewFetch()   # Makes API call to steam, calculates stats, and returns data to overview_arr
        self.compare_arr = self.RunCompareFetch()     # Makes API call to steam, finds common games, returns array with common games and hour counts to compare_arr

        self.fillOverviewEmbedArr()       # Creates all the pages (embeds) for the overview section, saves them in page_arr_over
        self.fillGameComparisonEmbeds()   # Creates all the pages (embeds) for the GbGC section, saves them in page_arr_GbGC
        self.updateCurrPage()             # Calls updateCurrPage to fill curr_pages with the initial pages for both sections

    #----------------------------------------------------------------------#


    