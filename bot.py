BOT_TOKEN = "MTIzMDk3NTU4OTk4OTYxNzcxNQ.GXLIUz.GsXzwKGHJbglu15ObRBJJVgLgf3RGt7PPu1B-I"
CHANNEL_ID = 1230976971996008478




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
            
            await message.channel.send("File generating...")              # Sends message to discord to verify that the name decoding worked
            
            temp_call = SteamStatsCall(input_arr)                         # creates SteamStatsCall class with the name & id array from decodeNames 

            call_arr.append(temp_call)                                    # adds the new class to the call_arr array

            o_msg = await message.channel.send(embed=call_arr[-1].over_curr_page)           # Sends the current page (should be first page) of the overview section
            
            await o_msg.add_reaction('⬅️')      # Adds arrow reactions to the message for page switching    
            await o_msg.add_reaction('➡️')

            g_msg = await message.channel.send(embed=call_arr[-1].test_GbGC_embed)

# Page swtiching logic
@client.event
async def on_reaction_add(reaction, user):                                       # Triggered whenever reaction is added to a message in discord, creates reaction and user variables

    if (user != client.user) and (reaction.message.author == client.user):       # Checks that 1; the user that made the reaction isn't itself, and 2; the message was sent by itself
        
        embed_id = reaction.message.embeds[0].footer.text                        # Grabs the ID of the embed that an arrow was clicked on, puts that ID in the embed_id variable for 
        embed_id = int(embed_id[-1])                                             # ease of use
        #FIXME: Currently only looks at the last character of the ID, so 
        #       above 9 it breaks, since at 10 it would only see the 0 
        #       and will start replacing the embed with call 0 when the page is
        #       switched. Need to do different string manipulation to get the enitre number 
        #       instead of just the last charchter

        '''NEW CODE CONCEPT: Want to add the game by game comparison part of this

            New parts required:

            - Create a variable amount of embeds for the GbGC depending on size to not overflow embed size limit

            - change how page_arr works so that it is a 2d aray of embeds, where coloums are pages for arbatrary user amounts, 
              and rows are the overview embed, followed by however many embeds needed for the GbGC

            - Change the message sending stuff to send out the first column of embeds in ONE message

            - change how the page switching works to update all embeds in the message on arrow click

            Things to research:

            - How to send multiple embeds in one message

            - How to edit message to resend multiple embeds
        
        '''
        

        if reaction.emoji == '➡️':                    # Checks for right arrow, calls the overPageRight function of the call 
            call_arr[embed_id].overPageRight()
            

        if reaction.emoji == '⬅️':                    # Checks for left arrow, calls the overPageLeft function of the call
            call_arr[embed_id].overPageLeft()

        await reaction.message.edit(embed=call_arr[embed_id].over_curr_page)     # Replaces the embed with the new current overview page, should have changed when the overPageRight or overPageLeft funciton was called
        
        #FIXME: Possiply move the clear_reactions to earlier in the process to avoid it being clicked twice by different people 
        await reaction.message.clear_reactions()         
        await reaction.message.add_reaction('⬅️')    # Removes all reactions and adds  them again, so that the user doesn't have to unreact to change the page again
        await reaction.message.add_reaction('➡️')

client.run(BOT_TOKEN)

