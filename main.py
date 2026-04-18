import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import asyncio

#Loading the config.txt file to add key and value pairs by stripping each line to a dictionary.
def loadConfig(): #Checks if config file exists.
    if(os.path.exists(f"configFiles/config.txt")):
        try:
            with open(f"configFiles/config.txt") as row:
                for i in row:
                    lineSplit = i.strip("\n").split(":")
                    configDictionary.update({lineSplit[0]: lineSplit[1]})
        except FileNotFoundError:
            print("File has not been found."), exit()
        except Exception as error:
            print("ERROR: " + str(error)), exit()
    else:
       input("Discord bot is offline because the config file doesn't exist."), exit()

configDictionary = {} #Dictionary of where configs are stored.
loadConfig() #Reads config file.
load_dotenv() #Load .env file.
token = os.getenv('BOT_TOKEN') #Get the bot's discord token.
errorVisible = True
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guild_scheduled_events = True
bot = commands.Bot(command_prefix='/',intents=intents)

#Load the bot and sync discord commands to bot.
@bot.event
async def on_ready():
    print("Bot is running!")
    try:
        syncedCMDS = await bot.tree.sync()
        print(f"Synced {len(syncedCMDS)} commands.")
    except Exception as e:
        print(f"Command Sync Error: {e}")
    
#Load python commands in the 'cogs' folder.
async def load(): #Loading cog python command files
    for filename in os.listdir("./cogs"):
        if(filename.endswith(".py")):
            await bot.load_extension(f"cogs.{filename[:-3]}")

#Bot activates from the discord bot token.
async def main():
    async with bot:
        await load()
        await bot.start(token)


#Statement to run the main method.
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot has successfuly exited.")