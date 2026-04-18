import discord
from discord.ext import commands
import os
from main import configDictionary


"""
    This Python events file was mainly used as a way to prevent spam messages, where any spam accounts that join and sent spam messages will be banned
    if the spam accounts meets any of the conditions:
        -The spam account that joins does not have a role. (Roles were not assigned immiedately upon joining)
        -The spam account mentions words in the scamWords.txt file a certain amount of times. (this number is hardcoded)

    Whenever a spam account gets banned, a message from the bot will be sent to the bot channel and the message will contain the following:
        -The username of the spam account that was banned.
        -Words that the spam account mentioned that got them banned.
        -A'bannedMessage.txt' file of their entire message. This was used for future reference in case I needed to update the 'scamWords.txt' file.
"""

class MessageEvents(commands.Cog):

    #Initalizes list of banned scam words.
    def __init__(self,bot):
        self.bot = bot
        self.bannedScammedWords = []

    #Read through the scamWords.txt and store the words into the array.
    def bannedWordsFiles(self,fileName):
        bannedWords = []
        if(os.path.exists(f"configFiles/{fileName}")):
            try:
                with open(f"configFiles/{fileName}") as line:
                    for i in line:
                        oneLine = i.strip("\n").strip("")
                        bannedWords.append(oneLine)
            except FileNotFoundError:
                print("File has not been found.")
            except Exception as error:
                print(f"ERROR: {error}")
        else:
            print("File doesn't exist.")
            
        return bannedWords
    
    #When the spam account gets banned, write their message from the temporary 'bannedMessage.txt' file.
    def messageFile(self,message):
        with open(f"bannedMessage.txt","x") as row:
            row.write(message)
        row.close()
    
    #Enables the message events Python file upon bot's launch.
    @commands.Cog.listener()
    async def on_ready(self):
        try:
            #Store scam words into the array.
            print("Message Events are online!")
            self.bannedScammedWords = self.bannedWordsFiles("scamWords.txt")
        except Exception as e:
            print("ERROR: " + str(e))


    @commands.Cog.listener()
    async def on_message(self,message):
        countBannedWords = 0
        usedBannedWords = []
        botChannel = self.bot.get_channel(int(configDictionary['botChannelID']))
        
        if(message.author == self.bot.user):
            return

        #If a user does not have a role and said a scam word, count the number of words they've said and store them in the userBannedWords array.
        if(len(self.bannedScammedWords) > 0 and len(message.author.roles) <= 1):
            for i in self.bannedScammedWords: #Banned Scam Words.
                if(i in message.content.lower()):
                    countBannedWords += 1
                    usedBannedWords.append(i)
        
        #If a message contains four of the banned words, ban the user.
        if(countBannedWords >= 5):
            await message.delete()
            
            #The bot sends a message in the bot channel and will display the spam accounts name, words they've said, and a txt file of their banned message.
            if(botChannel):
                #Shows a list of the words they've said.
                await botChannel.send(f"**{message.author}** has been banned from this server for possible spam using the following words and phrases:\n||{usedBannedWords}||")
                
                try: 
                    #Bans the user and creates textfile to send to the bot channel and be deleted immediately.
                    self.messageFile(message.content)
                    openFile = discord.File(f"bannedMessage.txt")
                    await botChannel.send(file=openFile)
                    openFile.close()
                    os.remove("bannedMessage.txt")
                    
                    #The bot will ban the discord account from the server for 'Possible Spam Account'.
                    await message.author.ban(reason="Possible Spam Account")
                except discord.Forbidden as e:
                    #Ensure that the bot has permissions before banning a user.
                    print("Bot is forbidden to ban: " + str(e))
                    await botChannel.send("This bot currently doesn't have permissions to ban any users.")
                except Exception as error:
                    print(f"ERROR: {error}")

            return

        if "" in message:
            return
    
        await self.bot.process_commands(message)

#Adds the MessageEvents cog to the Discord bot.
async def setup(bot):
    await bot.add_cog(MessageEvents(bot))