import discord
from discord.ext import commands
from discord import app_commands
from main import configDictionary, errorVisible

"""
    This Python command file simply just pings the bot and returns the latency time as well the version given from the 'config.txt' file.
    This command is used for admins only.
"""

class PingCMD(commands.Cog):
    #Sets variables from the configuration file.
    cooldowntime = int(configDictionary['coolDownTime'])
    adminRole = configDictionary['adminRole']

    def __init__(self,bot):
        self.bot = bot
        self.buildVersion = configDictionary['version']

    #Displays ping command online to console.
    @commands.Cog.listener()
    async def on_ready(self):
        print("Ping command is online!")

    #Adds command to command list on Discord to display the bot's ping and build version.
    @app_commands.command(name="pingbot", description="Pings the bot & returns latency and version. (ADMIN USE ONLY)")
    @app_commands.checks.has_any_role(adminRole)
    @app_commands.checks.cooldown(1, cooldowntime)
    async def pingbot(self,interaction: discord.Interaction):
        latencyValue = round(self.bot.latency * 1000,1)
        await interaction.response.send_message(f"Pong! - Response time: {latencyValue} ms | Build Version: {self.buildVersion}")


    #Cooldown applied on the ping command after use.
    @pingbot.error
    async def commandError(self,interaction: discord.Interaction,error):
        if(isinstance(error,app_commands.CommandOnCooldown)):
            remainingTime = round(error.retry_after,1)
            print("Command on a cool down.")
            await interaction.response.send_message(f"This command is on a cool down, please try again after {remainingTime} seconds.",ephemeral=errorVisible)

#Adds PingCMD cog to Discord Bot.
async def setup(bot):
    await bot.add_cog(PingCMD(bot))