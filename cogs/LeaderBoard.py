import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime as dt
import pytz
from main import configDictionary, errorVisible
import gspread
from google.oauth2.service_account import Credentials

"""
    During UAFS Rotaract, this leaderboard was used to rank volunteers based on the number of events attended, where students in the top 3
    spot would earn a prize for their contribution of the club.

    This leaderboard additionally uses the Google Sheets API to store names and number of participated events through the cloud and update 
    them with a single command without having store data locally through the text file. A Google Sheets credential file is needed as well as 
    the ID of the google sheet file for the code to access the Google Sheet.

    The google sheet should be formatted like the following:

    Name,Number of Participated Events,Email (Optional - Was not used)
    John Doe,5,johnDoe@email.com
    Jane Doe,12,janeDoe@email.com
"""


class LeaderBoard(commands.Cog):
    #Google sheet authorization and setting up credentials to connect to the google spreadsheet for leaderboard reading.
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file("sheetCredentials.json",scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(configDictionary['leaderBoardSheetID'])

    #Sets variables from the configDictionary configuration.
    adminRole = configDictionary['adminRole']
    memberRole = configDictionary['defaultRole']
    cooldownTime = int(configDictionary['coolDownTime'])

    #Calls constructor to set empty values needed.
    def __init__(self,bot):
        self.bot = bot
        self.studentData = []
        self.leaderboardString = ""
        self.footerText = configDictionary['footerText']    
        self.maxLeaderBoard = int(configDictionary['leaderBoardMax'])

    #Opens the spreadsheet for the array to read names and hours and sort them by highest hours on top. Then, return its array.
    def openSheet(self):
        fileArray = []
        try:
            fileArray = self.sheet.sheet1.get_all_values()
            fileArray.pop(0)
            fileArray.sort(key=lambda x: int(x[1]),reverse= True)
        except Exception as e:
            print(f"An error has occured: {e}")
        
        return fileArray
    
    #Setting up ordinal numbers in the leaderboard from the given number.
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
    
    #Returns a string value of all names, hours, ordinal numbers of all members listed in the google spreadsheet.
    def embedStringValue(self,theArray):
        lastUpdateDate = dt.now().astimezone(pytz.timezone('US/Central'))
        count = 0
        strValue = ""
        strValue+= f"#)  : Evts - Member Name\n\n"
        for index in range(self.maxLeaderBoard):
            try:
                if(theArray):
                    #If the number of hours are not tied together with an event on top, increment the count value.
                    if(index <= 0 or (theArray[index][1] != theArray[index-1][1])):
                        count += 1

                    #Shows emoji of medals for the top 3, otherwise print only print a number.
                    match count:
                        case 1:
                            strValue += "🥇st):\t "
                        case 2:
                            strValue += "🥈nd):\t "
                        case 3:
                            strValue += "🥉rd):\t "
                        case _:
                            strValue += f"{self.numSuffix(count)}):\t"

                    strValue += f"{theArray[index][1]} - {theArray[index][0]}\n"
                else:
                    raise IndexError()
            except IndexError:
                #If there are not enough members listed in the google sheet, print out question marks to fill empty slots.
                count += 1
                strValue += f" {self.numSuffix(count)})\t: ?? - ????????\n"
        
        #Bottom information on when the leaderboard has been updated and its last update time.
        strValue += f"\nLast Updated: {lastUpdateDate.strftime("%A")}, {lastUpdateDate.strftime("%B")} {lastUpdateDate.strftime("%d")} at {lastUpdateDate.strftime("%I")}:{lastUpdateDate.strftime("%M")} {lastUpdateDate.strftime("%p")} CST.\n" \
        "\nIf you believe an error has been made in this leaderboard, please contact the officers for assistance."
        
        #This is all in one string variable.
        return strValue

    #Setup the studentData array from the google sheet and leaderboard string upon bot launch.
    @commands.Cog.listener()
    async def on_ready(self):
        self.studentData = self.openSheet()
        self.leaderboardString = self.embedStringValue(self.studentData)
        print("Leaderboard commands are online!")

    #Command: '/updateleaderboard' (ADMIN) - Updates studentData array from the google sheet for any new data as well as leaderboard string.
    @commands.command()
    @commands.has_role(adminRole)
    @commands.cooldown(1,cooldownTime,commands.BucketType.user)
    async def updateleaderboard(self, ctx): #Updates leaderboard.
        self.studentData = self.openSheet()
        self.leaderboardString = self.embedStringValue(self.studentData)
        await ctx.send("Leaderboard has been updated!")

    #Discord Command: '/leaderboard - Returns string of leaderboard data to the current viewed discord channel to only the user.
    @app_commands.command(name="leaderboard",description="Shows leaderboard of everyone's volunteer hours in this server.")
    @app_commands.checks.has_any_role(adminRole,memberRole)
    @app_commands.checks.cooldown(1,cooldownTime)
    async def leaderboard(self, interaction: discord.Interaction): #Show current leaderboard privately as an embed.
        
        if(self.leaderboardString == ""):
            self.leaderboardString = "This leaderboard has not been updated on discord, please contact the officers for assistance."

        embed = discord.Embed(colour= discord.Color.blue(),title=f"Current Rotaract Leaderboard - Top {self.maxLeaderBoard} Volunteers"
                            ,description=self.leaderboardString,timestamp=dt.now())
        embed.set_footer(text=self.footerText, icon_url=interaction.guild.icon.url)
        await interaction.response.send_message(embed=embed,ephemeral=True)

    #Adds a cooldown to the leaderboard command.
    @leaderboard.error
    async def leaderBoardError(self, interaction: discord.Interaction,error):
        remainingTime = round(error.retry_after,1)
        print(error)
        if(isinstance(error,app_commands.CommandOnCooldown)):
            await interaction.response.send_message(f"This command is on a cool down, please try again after {remainingTime} seconds.",ephemeral=errorVisible)

    #Adds a cooldown to the update leaderboard command.
    @updateleaderboard.error
    async def updateBoardError(self,ctx,error):
        remainingTime = round(error.retry_after,1)
        print(error)
        if(isinstance(error,commands.CommandOnCooldown)):
            await ctx.send(f"This command is on a cool down, please try again after {remainingTime} seconds.")

#Adds LeaderBoard cog to the discord bot.
async def setup(bot):
    await bot.add_cog(LeaderBoard(bot))