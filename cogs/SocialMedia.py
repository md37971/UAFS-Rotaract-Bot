import discord
from discord.ext import commands
from discord import app_commands
from main import configDictionary
from main import errorVisible

"""
    The purpose of this python Social Media file is to simply just display social media from the UAFS Rotaract club. The user will type the social media command and be
    displayed of all of UAFS Rotaract's social media privately in the selected Discord Channel.
"""

class SocialMedia(commands.Cog):
    #Sets variables from the configuration dictionary.
    adminRole = configDictionary['adminRole']
    memberRole = configDictionary['defaultRole']
    cooldownTime = int(configDictionary['coolDownTime'])

    def __init__(self,bot):
        self.bot = bot

    #Displays a message that the social media command is active.
    @commands.Cog.listener()
    async def on_ready(self):
        print("Social commands are online!")

    #Adds social media command to the Discord server's command list and displays a message with social media links.
    @app_commands.command(name="socials",description="Replys back with Rotaract's social media.")
    @app_commands.checks.has_any_role(adminRole,memberRole)
    @app_commands.checks.cooldown(1,cooldownTime)
    async def socials(self, interaction: discord.Interaction):
        message = "## Thanks for joining the UAFS Rotaract Discord server! 😄\n" \
        "If you haven't, please join through **NUMALink** as well so that you offically become a member of UAFS Rotaract: \nhttps://uafs.presence.io/organization/rotaract\n\n" \
        "Additionally, you can also follow our **Instagram** for photos of our previous events and any future updates: \nhttps://www.instagram.com/uafs.rotaract/\n\n" \
        "**Stay tuned!** We'll post our events and meetings on our Instagram and Discord server soon! 😉"

        await interaction.response.send_message(message,ephemeral=True)

    #Adds a cooldown after the command is used.
    @socials.error
    async def commandError(self, interaction: discord.Interaction,error):
        if(isinstance(error,app_commands.CommandOnCooldown)):
            remainingTime = round(error.retry_after,1)
            print("Command on a cool down.")
            await interaction.response.send_message(f"This command is on a cool down, please try again after {remainingTime} seconds.",ephemeral=errorVisible)

#Adds social media cog file to the Discord Bot.
async def setup(bot):
    await bot.add_cog(SocialMedia(bot))