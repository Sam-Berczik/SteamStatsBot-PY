
CHANNEL_ID = 1230976971996008478

''' To-Do List:

    X Simplify fill functions into 1 function
    - Add more descriptive error messages for class logic failing. Catch and output exception?
    X Add user input for number of games in MPGL
    X Add user input for combining like games in MPGL (EX: combine oldrim and skyrim SE into 1 list entry)
        X Basic Functionality
        X Delete game slot instead of filling with zero's
    X Fix missing game names issue
        X Try using pre-downloaded json -> Succesfully used file, still missing names
        X Make seperate code that updates game_list json
            X Makes multiple calls and updates file with games missing from previous calls 
    - Add spill over mechanic for all(?) sections
    - FIGURE OUT USER SEARCH ITS PROBABLY POSSIBLE SOMEHOW -> Well, it is possible and it actually is and has been working, I just didn't realize it becuase it sucks. Steam display names don't have to be unique, so
'                                                             searching by the name that a person would recognize doesn't really work. User search will probably need some sort of user input, were the script attempts
'                                                             to search for the account, then shows the user a list of possible matches and lets them select. That seems hard and my friends don't use this stupid thing anyway

'''


import discord
import asyncio
import time
import yaml
from pprint import pprint

from SteamStatsFunc import *
from SteamStatsClass import *

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


with open("config.yaml", encoding="utf8") as config_file:
    config_data = yaml.safe_load(config_file)   


BOT_TOKEN = config_data.get('DISCORD_BOT_TOKEN')
STEAM_API_KEY = config_data.get('STEAM_API_KEY')

EMBED_STAT_COLOR = int(config_data.get('EMBED_STAT_COLOR'), 16)
EMBED_INPUT_COLOR = int(config_data.get('EMBED_INPUT_COLOR'), 16)

DEBUG = config_data.get('DEBUG')
DEBUG_NUM_MOST_PLAYED = config_data.get('DEBUG_NUM_MOST_PLAYED')
DEBUG_GAME_COMBO = config_data.get('DEBUG_GAME_COMBO')


call_arr = []       # Array that holds all the current calls of SteamStatsCall classes

# Acquires user choice for number of most played games and game combination
async def getUserInput(user_msg):
    # Defualt value
    num_games = 5

    # Embed used to show user choice mode is working
    embedVar = discord.Embed(title="Generating...", description="", color=EMBED_INPUT_COLOR)

    # Sends above embed
    bot_msg = await user_msg.channel.send(embed = embedVar)

    # Repeats until valid input is detected. Will register as invalid if user adds a random reaction, if the user waits to 
    # long or if another error is detected it will continue with defualt value (Currently defualt is 5, is set on line 48)
    valid_input = False
    while(not valid_input):

        valid_input = True

        embedVar = discord.Embed(title="How many most played games would you like to display?", description="Please wait for all numbers to appear", color=EMBED_INPUT_COLOR)
        await bot_msg.edit(embed = embedVar)
        await bot_msg.add_reaction('1️⃣')
        await bot_msg.add_reaction('2️⃣')
        await bot_msg.add_reaction('3️⃣')
        await bot_msg.add_reaction('4️⃣')
        await bot_msg.add_reaction('5️⃣')
        await bot_msg.add_reaction('6️⃣')
        await bot_msg.add_reaction('7️⃣')
        await bot_msg.add_reaction('8️⃣')
        await bot_msg.add_reaction('9️⃣')
        await bot_msg.add_reaction('🔟')

        def check(reaction, user):
                return user_msg == bot_msg

        try:
            reaction, user = await client.wait_for('reaction_add', timeout=30.0)

            await bot_msg.clear_reactions()

            if reaction.emoji == "1️⃣":
                num_games = 1
            elif reaction.emoji == "2️⃣":
                num_games = 2
            elif reaction.emoji == '3️⃣':
                num_games = 3
            elif reaction.emoji == '4️⃣':
                num_games = 4
            elif reaction.emoji == '5️⃣':
                num_games = 5
            elif reaction.emoji == '6️⃣':
                num_games = 6
            elif reaction.emoji == '7️⃣':
                num_games = 7
            elif reaction.emoji == '8️⃣':
                num_games = 8
            elif reaction.emoji == '9️⃣':
                num_games = 9
            elif reaction.emoji == '🔟':
                num_games = 10
            else:
                error_embed = discord.Embed(title="Reaction not recognized please try again", description="", color=EMBED_INPUT_COLOR)

                await bot_msg.edit(embed=error_embed)
                valid_input = False
                time.sleep(5)

        except asyncio.TimeoutError:
            error_embed = discord.Embed(title=f"Timeout error, using default ({num_games})", description="", color=EMBED_INPUT_COLOR)

            await bot_msg.edit(embed = error_embed)

            await bot_msg.clear_reactions()

    combine = False

    valid_input = False
    while(not valid_input):

        valid_input = True

        embedVar = discord.Embed(title="Combine like games?", description="Ex: Original skyrim + skyrim special edition -> skyrim", color=EMBED_INPUT_COLOR)
        await bot_msg.edit(embed= embedVar)

        await bot_msg.add_reaction('✅')
        await bot_msg.add_reaction('❌')

        try:
            reaction, user = await client.wait_for('reaction_add', timeout=30.0)

            await bot_msg.clear_reactions()

            if reaction.emoji == '✅':
                combine = True
            elif reaction.emoji == '❌':
                combine = False
            else:
                valid_input = False

                error_embed = discord.Embed(title="Reaction not recognized please try again", description="", color=EMBED_INPUT_COLOR)

                await bot_msg.edit(embed=error_embed)
                valid_input = False
                time.sleep(5)
        except:
            error_embed = discord.Embed(title="Timeout error, using default (Don't combine)", description="", color=EMBED_INPUT_COLOR)

            await bot_msg.edit(embed = error_embed)

            await bot_msg.clear_reactions()

    return bot_msg, num_games, combine

# Prints message to console to say it succesfully initilized
@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')

# Logic that is called whenever a message is sent, this is what creates new calls and sends the initial embeds
@client.event
async def on_message(message):

    if message.content.startswith('$SteamStats'):        # Checks for messages with the keyword $SteamStats at the begining     

        input = message.content.split()                  # Breaks up the message and then removes the keyword so its just the names 
        input.pop(0)

        input_arr = decodeNames(input)                   # Sends the names from the messages to decodeNames function (Found in SteamStatsFunc file)
#                                                        # Returns array with Name and steam user ids for each person


        if (input_arr[0] == "error"):                                                        # Error check, decodeNames returns array with only "error" and the name    
            await message.channel.send(f"Error: Could not assign ID to {input_arr[1]}")      # that didn't work in it when it can't assign an id and name to an input. 
        else:
            msg = 0

            if DEBUG:
                num_games = DEBUG_NUM_MOST_PLAYED
                combine_games = DEBUG_GAME_COMBO
                embedVar = discord.Embed(title="Debug enabled, using defualt values", description="", color=EMBED_INPUT_COLOR)
                msg = await message.channel.send(embed = embedVar)
            else:
                msg, num_games, combine_games = await getUserInput(message)


            temp_embed = discord.Embed(title="Generating...", description="", color=EMBED_INPUT_COLOR)

            await msg.edit(embed= temp_embed)

            
            try:

                temp_call = SteamStatsCall(input_arr, num_games, combine_games, DEBUG)     # creates SteamStatsCall class with the name & id array from decodeNames 
#                                                                                   # function, and the user input for number of most played games and combining like games
                call_arr.append(temp_call)                                    # adds the new class to the call_arr array

                await msg.edit(embeds = call_arr[-1].curr_pages)              # Sends the current page (should be first page) of embeds

                await msg.add_reaction('⬅️')      # Adds arrow reactions to the message for page switching    
                await msg.add_reaction('➡️')

            except RuntimeError as e:
                if DEBUG: print("RuntimeError while generating stats:", e)
                await message.channel.send(content = f"Steam API error: {e}")

            except Exception as e:
                if DEBUG: print("Error generating stats or filling embeds:", e)
                await message.channel.send(content = f"Error generating stats or filling embeds: {e}")
            


# Page swtiching logic
@client.event
async def on_reaction_add(reaction, user):     # Triggered whenever reaction is added to a message in discord, creates reaction and user variables

    # Checks that 1; the user that made the reaction isn't itself, and 2; the message was sent by itself
    if (user != client.user) and (reaction.message.author == client.user):     

        is_stat_block = False

        try:                                                                # Checks for the 'Stat' in the beginning of the footer in the embed,
            check_embed_footer = reaction.message.embeds[0].footer.text     # will set is_stat_block to true is_stat_block will remain false and 
            check_embed_footer = check_embed_footer.split()                 # the program will assume the reacted message is not a stat call block 
            check_embed_footer = check_embed_footer[0]                      # if either the first word of the footer is not 'Stat' or if it
#                                                                           # encounters an error while trying to get and compare the footer, i.e. 
            if check_embed_footer == "Stat":                                # the message doesnt contain an embed or the embed doesn't contain a footer
                is_stat_block = True                                        #
            else:                                                           #
                is_stat_block = False                                       #
        except:                                                             #
            is_stat_block = False                                           #

        await reaction.message.clear_reactions()

        if is_stat_block:
            embed_id = reaction.message.embeds[0].footer.text        # Grabs the ID of the embed that an arrow was clicked on, puts that ID in the embed_id variable for 
            embed_id = embed_id.split()                              # ease of use
            embed_id = int(embed_id[-1])                             #


            if reaction.emoji == '➡️':                    # Checks for right arrow, calls the overPageRight function of the call 
                call_arr[embed_id].PageRight()
                

            if reaction.emoji == '⬅️':                    # Checks for left arrow, calls the overPageLeft function of the call
                call_arr[embed_id].PageLeft()

            await reaction.message.edit(embeds=call_arr[embed_id].curr_pages)     # Replaces the embed with the new current overview page, should have 
            #                                                                     # changed when the overPageRight or overPageLeft funciton was called
                    
            await reaction.message.add_reaction('⬅️')    # Removes all reactions and adds  them again, so that the user doesn't have to unreact to change the page again
            await reaction.message.add_reaction('➡️')

client.run(BOT_TOKEN)

