BOT_TOKEN = "MTIzMDk3NTU4OTk4OTYxNzcxNQ.GXLIUz.GsXzwKGHJbglu15ObRBJJVgLgf3RGt7PPu1B-I"
CHANNEL_ID = 1230976971996008478

''' To-Do List:

    - Simplify fill functions into 1 function
    - Add more descriptive error messages for class logic failing. Catch and output exception?
    - Add user input for number of games in MPGL
    - Add user input for combining like games in MPGL (EX: combine oldrim and skyrim SE into 1 list entry)
    - Add spill over mechanic for all(?) sections
    - FIGURE OUT USER SEARCH ITS PROBABLY POSSIBLE SOMEHOW

'''


import discord
#from NameDecoder import *
from SteamStatsFunc import *
from SteamStatsClass import *

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

call_arr = []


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
            
            await message.channel.send("Generating...")              # Sends message to discord to verify that the name decoding worked
            
            try:
                temp_call = SteamStatsCall(input_arr)                         # creates SteamStatsCall class with the name & id array from decodeNames 

                call_arr.append(temp_call)                                    # adds the new class to the call_arr array

                msg = await message.channel.send(embeds = call_arr[-1].curr_pages)           # Sends the current page (should be first page) of embeds
                
                await msg.add_reaction('⬅️')      # Adds arrow reactions to the message for page switching    
                await msg.add_reaction('➡️')
            except:
                await message.channel.send(content = "Error generating embeds, most likey casued by too many games in the game by game comparison section")

# Page swtiching logic
@client.event
async def on_reaction_add(reaction, user):                                       # Triggered whenever reaction is added to a message in discord, creates reaction and user variables

    if (user != client.user) and (reaction.message.author == client.user):       # Checks that 1; the user that made the reaction isn't itself, and 2; the message was sent by itself
        await reaction.message.clear_reactions()

        embed_id = reaction.message.embeds[0].footer.text                        # Grabs the ID of the embed that an arrow was clicked on, puts that ID in the embed_id variable for 
        embed_id = embed_id.split()                                              # ease of use
        embed_id = int(embed_id[-1])


        if reaction.emoji == '➡️':                    # Checks for right arrow, calls the overPageRight function of the call 
            call_arr[embed_id].PageRight()
            

        if reaction.emoji == '⬅️':                    # Checks for left arrow, calls the overPageLeft function of the call
            call_arr[embed_id].PageLeft()

        await reaction.message.edit(embeds=call_arr[embed_id].curr_pages)     # Replaces the embed with the new current overview page, should have changed when the overPageRight or overPageLeft funciton was called
        
                 
        await reaction.message.add_reaction('⬅️')    # Removes all reactions and adds  them again, so that the user doesn't have to unreact to change the page again
        await reaction.message.add_reaction('➡️')

client.run(BOT_TOKEN)

