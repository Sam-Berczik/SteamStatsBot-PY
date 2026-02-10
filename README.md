# SteamStatsBot-PY

Discord Bot that takes in steam account names and sends embeds with information about the accounts

## Data Sections:
The bot returns 3 sections that have different types of data in them, as detailed below. 

Discord's embeds only support a maximum of 3 coloumns of information, which means that there is only space for a label coloumn and 2 user data coloumns. To display more users a page system is used. 

The pages are fliped by clicking on left and right arrow reations that the bot adds to the bottom of the message. The label coloumn remains frozen on the left side but the account data coloumns will flip through all the users specified in the call.

### Account Overview:
Shows general stats about the account, such as total hours played and most played game. This section is individual to each account.

**Example:**

![](/Example%20Photos/AccountOverviewExample.png)

### Game By Game Comparison:
This section shows a comparison of how may hours by each account has played every game that they all own.

**Example:**

![](/Example%20Photos/GbGC_Example.png)

### Most Played Games
This section lists the most played games of each account. During a call the bot will ask how many games to list in this section (can only be 1 - 10).

**Example:**

![](/Example%20Photos/MPG_Example.png)


## Calling Command:
Called in disord with the following command:

`$SteamStats <Account 1> <Account 2> <Account 3> ... `

Accounts will show up in the order listed in the call, any number of accounts could theoretically be called.

### User "Search":
User search is currently not working, so the users are currently looked up in a dictionary in the SteamStatsFunc.py file. To add a user to the dictionary you need to find their steam ID number, Add a list with their steam ID number and the name you want to show up in the discord embed, and then map and alias you want to match to that account to the new list you made in the decode_dict

### Call options:
When you make a call to the bot the first thing that will come up is the user input embed, that first asks how many games to display in the Most Played Game section, then it asks you if you want to combine 'like' games. You answer both by clicking on a reaction that the bot will add to the message. 

'Like' games are intended to be games that have multiple versions of what is essentially the same game, such as origninal Skyrim and Skyrim Special Edition. The list of games that get combined when combine like games is enabled can be configured in the config.yaml file.

**Most Played Games Example:**

![](/Example%20Photos/User_Input_Message_MPGM.png)

**Most Played Games Example:**

![](/Example%20Photos/User_Input_Message_Combinepng.png)






