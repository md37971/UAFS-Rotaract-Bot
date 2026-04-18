import discord
from discord.ext import commands
from datetime import datetime as dt
import pytz
from main import configDictionary

"""
    This Python command file requests all of the current discord server's event list from the Discord API to be stored to an array called 'eventsArray'.
    There is also a second array paired called 'booleanEvents', which determines whether or not a discord server event has been announced previously or not to 
    prevent duplicate announcements.

    For each event, the boolean values associated to an event is as follows:
        -TRUE: This event can be announced and has not been anounced yet.
        -FALSE: This event cannot be announced due to already being announced prior.
        
    The boolean events array for each event will have their boolean values reset to TRUE when these events occur.
        -When the bot has restarted.
        -When a new discord event has been created in the discord server.
        -When a discord event has been deleted in the discord server.
        -When the '/reloadevents' command is sent.
    """

class AnnounceEvent(commands.Cog):
    #Sets variables for configuration from dictionary keys.
    adminRole = configDictionary['adminRole']
    eventAPICooldown = int(configDictionary['eventAPICooldown'])
    cooldown = int(configDictionary['coolDownTime'])

    #Calls constructor for empty arrays and setup configuration.
    def __init__(self,bot):
        self.bot = bot
        self.reminderChannelID = int(configDictionary['reminderChannelID'])
        self.eventsArray, self.booleanEvents = [], []

    #Fetches server event list from API.
    async def updateBooleanEvents(self):
        try:
            for guild in self.bot.guilds:
                self.eventsArray = await guild.fetch_scheduled_events()
                print("Events array has been refreshed!")
        except discord.HTTPException:
            print("An error has occured with requesting data from Discord's API")
        self.eventsArray = sorted(self.eventsArray,key=lambda event: event.start_time)
        self.booleanEvents = [True for i in self.eventsArray]
    
    #Message that the event announcement command is online to console.
    @commands.Cog.listener()
    async def on_ready(self):
        print("Event announcement commands are online!")

    #Notifies that a discord event has been created to console and updates boolean events array.
    @commands.Cog.listener()
    async def on_scheduled_event_create(self,event):
        print(f"{event.name}: A new event has been created.")
        await self.updateBooleanEvents()

    #Notifies that a discord event has been deleted to console and updates boolean events array.
    @commands.Cog.listener()
    async def on_scheduled_event_delete(self,event):
        print(f"{event.name}: An event has been deleted")
        await self.updateBooleanEvents()

    #'/remindevent (num value)' (ADMIN) - Command to send a reminder for an event to be sent to the reminder channel.
    @commands.command()
    @commands.has_role(adminRole)
    @commands.cooldown(1,cooldown,commands.BucketType.default)
    async def remindevent(self,ctx,*,msg):
        try:
            #Channel ID to send the remind message to.
            remindChannel = self.bot.get_channel(self.reminderChannelID)

            #Error handling - Block command request if there are no events to remind and the value is not a digit.
            if(len(self.eventsArray) <= 0):
                await ctx.send("There are no events to remind.")
                return
            elif(msg.isdigit() == False):
                raise TypeError()

            #Passes handling - Gather event data in the events array along with the event's values into variables.
            indexLocation = int(msg)
            if((indexLocation - 1 >= 0 and indexLocation - 1 < len(self.eventsArray))):
                if(self.booleanEvents[indexLocation - 1]):
                    self.booleanEvents[indexLocation - 1] = False
                    eventData = self.eventsArray[indexLocation - 1]
                    eventTitle = eventData.name
                    eventDescription = eventData.description
                    eventLocation = eventData.location
                    eventStart = eventData.start_time.astimezone(pytz.timezone('US/Central'))
                    eventEnd = eventData.end_time.astimezone(pytz.timezone('US/Central'))

                    #This is the remind message that will be sent, with the event's values and their information organized.
                    remindMessage=f"# 📣 UPCOMING EVENT REMINDER 📣\n\n" \
                    f"Hello everyone, this is a command initiated announcement that we have the following event starting soon!\n\n" \
                    f"❓ Event Name: **{eventTitle}**\n" \
                    f"📍 Location: **{eventLocation}**\n" \
                    f"📅 Date: **{eventStart.strftime("%A")}, {eventStart.strftime("%B")} {eventStart.strftime("%d")}**\n" \
                    f"⏰ Time: **{eventStart.strftime("%I")}:{eventStart.strftime("%M")} {eventStart.strftime("%p")} - {eventEnd.strftime("%I")}:{eventEnd.strftime("%M")} {eventEnd.strftime("%p")} CST**\n\n" \
                    f"**-Description-**\n" \
                    f"{eventDescription}\n\n" \
                    f"**We hope to see you at the event! Please contact the officers if you have any questions, thank you! 🙂 **" \

                    #Send the remind message to the remind channel.
                    if(remindChannel):
                        await remindChannel.send(remindMessage)
                    else:
                        await ctx.send(remindMessage)
                else:
                    #If the event's boolean value is set to false because it's already been notified.
                    print("Event already reminded.")
                    await ctx.send(f"The selected event has already been reminded!")                
            else:
                #If the user types an event value that's out of bounds from the eventsArray.
                await ctx.send(f"User input is out of bounds. There are {len(self.eventsArray)} active events shown in the list.")
                print("Out of bounds from event list.")
        except TypeError:
            #If the user types an event value that is not an integer or an invalid input.
            await ctx.send("Event number must represent a positve integer.")
            print("Invalid user input.")
        except Exception as error:
            await ctx.send("ERROR: " + str(error))
            print(error)

    @commands.command()
    @commands.has_role(adminRole)
    @commands.cooldown(1,cooldown,commands.BucketType.default)
    async def peekevent(self,ctx,*,msg):
        #Preview the event in chat before announcing based on its value - recomended to check to see what event you'll be sending before posting.

        try:
            #If there are no events in the eventsArray or if a user's input is invalid.
            if(len(self.eventsArray) <= 0):
                await ctx.send("PEEK: No events to peek.")
                return
            elif(msg.isdigit() == False):
                raise TypeError()
            
            #Gather the event's values and store them into variables before preview from the given index location provided by the user.
            indexLocation = int(msg)
            if(indexLocation - 1 < 0 or indexLocation - 1 >= len(self.eventsArray)):
                await ctx.send("User input is out of bounds of the array.")
            else:
                if(self.booleanEvents[indexLocation - 1]):
                    eventData = self.eventsArray[indexLocation - 1]
                    eventStart = eventData.start_time.astimezone(pytz.timezone('US/Central'))
                    eventEnd = eventData.end_time.astimezone(pytz.timezone('US/Central'))

                    message = f"Event Name: {eventData.name}\n"\
                    f"Location: {eventData.location}\n" \
                    f"Date: {eventStart.strftime("%A")}, {eventStart.strftime("%B")} {eventStart.strftime("%d")}\n" \
                    f"Time: {eventStart.strftime("%I")}:{eventStart.strftime("%M")} {eventStart.strftime("%p")} - {eventEnd.strftime("%I")}:{eventEnd.strftime("%M")} {eventEnd.strftime("%p")} CST\n" \
                    f"Event Description: " \
                    f"{eventData.description}"
                    
                    await ctx.send(message)
                else:
                    #If the event has already been reminded.
                    await ctx.send("PEEK: The selected event has already been reminded!")
        except TypeError:
            #If the events peek value is not an integer or an invalid input.
            print("Peek msg is not an integer.")
            await ctx.send("PEEK: Input must represent a positive integer.")
        except Exception as error:
            print("ERROR: " + str(error))
            await ctx.send("ERROR: " + str(error))

    #'/reloadevents' (ADMIN) - Resets each event's boolean values so that it can be announced again and refreshes the eventsArray to reload events from the discord server.
    @commands.command()
    @commands.has_role(adminRole)
    @commands.cooldown(1,eventAPICooldown,commands.BucketType.default)
    async def reloadevents(self,ctx):
        print("Reloading events.")
        await ctx.send("Refreshing server event array...")
        await self.updateBooleanEvents()
        await ctx.send("Events array has been reloaded.")

    #Forces a cooldown to send a message and give a timer to when the command can be ran again to prevent spamming.
    @reloadevents.error
    @remindevent.error
    @peekevent.error
    async def cooldown_error(self,ctx, error):
        if(isinstance(error,commands.CommandOnCooldown)):
            remainingTime = round(error.retry_after,1)
            timeLabel = "seconds"
            if(remainingTime > 60):
                remainingTime = round(error.retry_after / 60,1)
                timeLabel = "minutes"
            print("Command on a cooldown.")
            await ctx.send(f"This command is on a global cooldown, please try again after {remainingTime} {timeLabel}")
        print(error)

#Adds AnnounceEvent cog to the Discord bot.
async def setup(bot):
    await bot.add_cog(AnnounceEvent(bot))