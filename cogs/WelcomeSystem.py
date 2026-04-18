import discord
from discord.ext import commands
from datetime import datetime as dt
from PIL import Image
from io import BytesIO
import os
import requests
import random
from main import configDictionary

"""
The purpose of the Bot's welcome system is to send a welcome message to the welcome channel that a new user has joined the server.
The bot will send a message to the welcome channel containing the following:
    -Username
    -Their profile picture from Discord's API to saved as png and deleted immiedately.
    -Member count after joining.
"""

class WelcomeSystem(commands.Cog):
    #Sets variables from the configuration files.
    def __init__(self,bot):
        self.bot = bot
        self.welcomeChannelID = int(configDictionary['welcomeChannelID'])
        self.footerText = configDictionary['footerText']
        self.defaultRole = configDictionary['defaultRole']

    #Returns string of their ordinal number after joining.
    def numSuffix(self,number = 0):
        numToString = str(number)
        suffix = numToString[len(numToString) - 1:len(numToString)]
        
        if(number >= 11 and number <=13):
            return f"{number}th"
        
        elif(int(suffix) >= 1 and int(suffix) <= 3):
            match int(suffix):
                case 1:
                    return f"{number}st"
                case 2:
                    return f"{number}nd"
                case 3:
                    return f"{number}rd"
        
        elif((int(suffix) >= 4 and int(suffix) <= 9) or int(suffix) == 0):
            return f"{number}th"

        return number

    #Displays a message that the welcome system is online in the console.
    @commands.Cog.listener()
    async def on_ready(self):
        print("Welcome System is online!")
    
    #All events that occur when a new user joins the discord server.
    @commands.Cog.listener()
    async def on_member_join(self,member):
        try:
            #Get the channel ID of the welcome channel to send the notification to.
            welcomeChannel = self.bot.get_channel(self.welcomeChannelID)

            if(welcomeChannel):
                print("A new member has joined.")
                    
                #Array containing list of intro text message to select.
                responseArray = [f"Please welcome, {member.mention}!",
                                f"Introducing: {member.mention}!",
                                f"We have a new member. Hello, {member.mention}!"]
                
                #Array containing a list of messages to send inside the embed header to select.
                helloHeader = [f"Hello, {member.name}!",
                            f"Hi there, {member.name}!",
                            f"Good to see you {member.name}!",
                            f"Salutations, {member.name}!",
                            f"{member.name} has joined the game."]
                
                #Array containing ID's of Discord stickers waving.
                waveStickerIDs = [
                    831570715471380550,
                    816086581509095424,
                    816087792291282944,
                    781291131828699156,
                    783787234091466793,
                    749054660769218631,
                    754108890559283200,
                    751606379340365864
                ]

                #Randomly select an element in the responseArray.
                await welcomeChannel.send(responseArray[random.randint(0,len(responseArray) - 1)] + " 👋")
                
                #PFP Image Url - We will get the user's Discord avatar and save it as a png file from their URL.
                pfpUrl = requests.get(member.avatar.url)
                pfpUrl = Image.open(BytesIO(pfpUrl.content))
                pfpUrl.save("welcomePFP.png")
                file = discord.File("welcomePFP.png")
                
                #The entire embed message that will be sent along with their profile picture.
                currentMemberCount = member.guild.member_count
                ordinalResult = self.numSuffix(currentMemberCount)
                embed = discord.Embed(colour = discord.Color.blue(),title=helloHeader[random.randint(0,len(helloHeader) - 1)],
                                            description= f"Welcome {member.name} to the {member.guild.name} Discord server!\n\nYou are the {ordinalResult} member in this server.\n\nEnjoy your stay here!",
                                            timestamp=dt.now())
                embed.set_footer(text=self.footerText, icon_url=member.guild.icon.url)
                embed.set_thumbnail(url="attachment://welcomePFP.png")
                await welcomeChannel.send(file=file,embed=embed)
                file.close()
                
                #Deletes the user's discord profile picture from the files.
                if(os.path.exists("welcomePFP.png")):
                    os.remove("welcomePFP.png")
                else:
                    print("PFP Image file doesn't exist.")

                #Sending random wave sticker to the welcome channel along with their embed messages.
                sticker = await self.bot.fetch_sticker(waveStickerIDs[random.randint(0,len(waveStickerIDs) - 1)])
                await welcomeChannel.send(stickers=[sticker])


                #This code was commented below and was not used during actual use of the Discord bot, but optional if you want to run the code below as well.
                #It simply just assigns a welcome role when a new user joins automatically.
                """                
                welcomeRole = discord.utils.get(member.guild.roles, name = self.defaultRole)
                if(welcomeRole):
                    print("Welcome role given.")
                    await member.add_roles(welcomeRole)
                else:
                    print("Member role doesn't exist.")
                """
                
            else:
                print("Channel has not been found.")
        except Exception as error:
            print("ERROR")

#Adds welcome system cog to the Discord Bot.
async def setup(bot):
    await bot.add_cog(WelcomeSystem(bot))
    