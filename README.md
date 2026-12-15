# <b>UAFS Rotaract BOT</b>
UAFS Rotaract Bot is a Discord bot project made use for the UAFS Rotaract Discord server, giving members more interaction inside server, using discord.py to request data from Discord's API. It contains features such as an event announcer, leaderboard, welcome system, and etc. More details about the features have been listed below. This project was made possible by using <a href="https://discordpy.readthedocs.io/en/stable/#">discord.py</a>, which is an API wrapper for Python.

## <b>Navigation</b>
- [UAFS Rotaract BOT](#uafs-rotaract-bot)
  - [Navigation](#navigation)
  - [About](#about)
  - [Technology Used \& APIs](#technology-used--apis)
  - [Features](#features)
  - [Setup](#setup)
    - [Part I - Install Required Python Modules](#part-i---install-required-python-modules)
    - [Part II - Create a Discord Bot ](#part-ii---create-a-discord-bot-)
    - [Part III - Setup the Config Text Files](#part-iii---setup-the-config-text-files)
    - [Part IV - Setup the Google Sheets Leaderboard](#part-iv---setup-the-google-sheets-leaderboard)
  - [List of Commands](#list-of-commands)

## <b>About</b>
This project is a Discord Bot that I developed in the Summer 2025 prior to my position serving as Treasurer for UAFS Rotaract. During the Summer, I wanted to experiment with requesting data from an API and thought about ideas on where I can pull data for my next project. Since I use Discord a lot and UAFS Rotaract used Discord as their new form of communication, I thought about taking advantage of developing a Discord bot for members of the club to use and see what's like to request data from an API.

<img src="https://github.com/md37971/portfolioSite1/blob/main/images/projectPage/rotaractBot.png?raw=true" width="400" height="475">

## <b>Technology Used & APIs</b>
- Python
- discord.py (For Discord's API)
- Google Sheets API

## <b>Features</b>
- <b>Welcome System:</b> Sends a welcome message in the welcome channel to introduce new users by displaying who they are and a wave sticker to them.
- <b>Event Announcer:</b> Announce an event listed in your Discord server to display in your announcement channel and its information.
- <b>Leaderboard:</b> Using Google Sheets API, we can rank volunteer names based on the number of events participated.
- <b>Social Media Command:</b> Display a list of UAFS Rotaract's social media.

## <b>Setup</b>
This Discord Bot project takes a bit to setup, but the following instructions should allow you to setup the bot and experiment with it.

### <b>Part I - Install Required Python Modules</b>
  There are a few Python modules that'll need to be installed before using. The modules required are listed in the ```requirements.txt``` file.
1) Ensure that Python is installed in your machine.
2) Then, go to Command Prompt and go to the file path of where the ```requirements.txt``` file is.
3) Then, run the following command in the Command Prompt: You should have the modules installed after running this. 
```bash
pip install -r requirements.txt
```

### <b>Part II - Create a Discord Bot </b>
You'll obviously need a Discord bot for this project to run.

1) Once you have a Discord account, go to the Discord Application portal and create a new application.
2) When the bot is created, you'll want to go to the bot's settings and enable the following boxes.
   - Enable ```SERVER MEMBERS INTENT``` and ```MESSAGE MEMBERS INTENT```
   - Check ```bot``` from OAuth2.
3) Go to the bot's permissions and enable the following permissions.
  - Manage Roles
  - View Channels
  - Send Messages
  - Manage Messages
  - Embed Links
  - Attach Files
  - Read Message History
  - Use External Emojis
4) Invite the bot to your Discord server.
5) Then, you'll have to create a ```.env``` file in the same directory as the ```main.py``` file, and write the following into the ```.env``` file. A ```.env.example``` file has been provided as an example.
   ```bash
   BOT_TOKEN=DISCORD_BOT_TOKEN
   ```



### <b>Part III - Setup the Config Text Files</b>
These files are used to configure the bot's settings.

1) Inside the ```configFiles``` folder, there are two text files, named ```config.txt``` and ```scamWords.txt```.
2) The ```config.txt``` file should contain text that'll formatted as a key:value pair, which'll be stored in a dictionary to setup configurations for the Discord bot.
 ```
welcomeChannelID:(Insert Welcome Channel ID)
reminderChannelID:(Insert Reminder Channel ID)
botChannelID:(Insert Bot Command Channel ID)
footerText:Rotaract BOT
adminRole:(Case-Sensitive Admin Role Name)
defaultRole:(Case-Sensitve Default Role Name)
version:PUBLIC
coolDownTime:30
eventAPICooldown:3600
leaderBoardMax:10
leaderBoardSheetID:(Insert Google Sheet ID)
```
3)  These values are all stored in a dictionary.
    -   ```welcomeChannelID```, ```reminderChannelID```, and ```botChannelID``` will have their values to be their respective channel IDs. This is where the bot will send a message depending on its task, ensuring that the channels are organized from what the bot is doing.
        -   Note: In Discord, you can right click on a Channel and copy its ID to store in the text file.
    - ```footerText``` displays on what the footer will say in the embed message.
    - ```adminRole``` and ```defaultRole``` is the name of the admin role and default role in the Discord server. NOTE: ROLE NAMES CASE-SENSITIVE!
    - ```version``` - Displays bot's build version.
    - ```coolDownTime``` and ```eventAPICooldown``` - Timer <b>(in seconds)</b> of an event API and message cooldown after a command was sent.
    - ```leaderBoardMax``` - Number of people to be displayed when the leaderboard command is used.
    - ```leaderBoardSheetID``` - ID of google sheet, will be explained later in the instructions.
    - ```bannedWordCount``` - How many words a spam account needs before it gets deleted and banned.
4) Complete the values of the ```config.txt``` of what you wish.
5) There is also the ```scamWords.txt```, this is where any scam words can be listed in this text file. It should be in this format:
```
word1
word2
word3
```

### <b>Part IV - Setup the Google Sheets Leaderboard</b>
A major component of this Discord bot is the use of a leaderboard, using Google Sheets to store leaderboard data in the cloud and easy refreshing to update the leaderboard's contents. You will need to sheet credentials and the ID value for the google sheet used.

1) Using Google Cloud console, you will need to start a new project and navigate inside the project.
2) Inside the project, you'll need to enable API services, specifically for Google Sheets API.
3) Then, make a service account inside the project and give it an editor role.
4) You'll then download the credential's key and copy and paste it into the ```sheetCredentials.json``` file.
5) You'll then create a google spreadsheet inside the project.
6) The credentials should contain the service account's email, which is how the bot will modify the spreadsheet. Share that email on the spreadsheet and give it the editor role.
7) On the Sheet's URL, there is an ID after ```/spreadsheets/d/```. This is the ID of the spreadsheet, paste that ID into the ```config.txt```.
 
## List of Commands

<b>Miscelleanous Commands</b>
- ```/pingbot``` - Sends a ping request to the discord bot and returns the bot's latency and build version.
- ```/socials``` - Returns links to Rotaract's social media and NumaLink page.

<br><b>Event Reminder Commands</b>
- ```/remindevent (1 - # of listed events)``` - sends a command initiated announcement to the announcement channel to simply remind members of an event listed on the discord server's event list. (Currently doesn't ping everyone at the moment)

> [!NOTE] 
THE EVENT LISTS ARE SORTED BASED ON THE EARLIEST START TIME. For example, if you want to remind members of an event today, you would do the following: ```/remindevent 1```.
Or if you want to send another reminder of an event on the second place of the event list, you would do: ```/remindevent 2```. 

> [!NOTE] 
Each event can only be initiated with the command ONCE to prevent accidental duplicate reminders. The bot will reply back if the event was already reminded.

- ```/reloadevents``` - Command that resets the duplicates and refreshes the server event list in the code. Should be used ideally when an event has been edited or if an event is over.

- ```/peekevent (1 - # of listed events)``` - Sends brief preview of what event will be posted.

<br><b>Leaderboard Commands</b>
- ```/updateleaderboard``` - Updates bot's leaderboard from the leaderboard google sheet.
- ```/leaderboard``` - Shows current leaderboard rankings and last update to the user.
