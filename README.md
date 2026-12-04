# MyDiary.net

A Flask and SQLite diary application originally built for CS50x 2021.
Follow the steps below to run a local demo with a new, empty database.

## Local demo only

Do not deploy this version publicly or enter sensitive information. Server-side
ownership/privacy checks and CSRF protection still need work. A private flag in
the UI is not sufficient protection against direct requests to diary routes.

The historical tracked `mydiary.net/diary.db` contains existing records. The app
does not use it by default. Its contents and Git history remain public until
separately reviewed and remediated; ignoring new local data does not remove it.

## Setup on macOS or Linux

Use Python 3.10 or later and Git. In a terminal:

```bash
git clone https://github.com/NathanSatyabrata/mydiary.net.git
cd mydiary.net
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r mydiary.net/requirements.txt
python -m flask --app mydiary.net/application.py run
```

There are two nested folders named `mydiary.net`: the repository and the app.
Run the commands above from the repository root, where this README lives.

## Setup on Windows PowerShell

```powershell
git clone https://github.com/NathanSatyabrata/mydiary.net.git
cd mydiary.net
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r mydiary.net/requirements.txt
.venv\Scripts\python.exe -m flask --app mydiary.net/application.py run
```

## Open the website after starting Flask

Flask does **not** automatically open a browser. After the final setup command,
wait until your terminal displays:

```text
 * Running on http://127.0.0.1:5000
INFO: Press CTRL+C to quit
```

Leave that terminal running. Open Safari, Chrome, or another browser on the
same computer and enter **http://127.0.0.1:5000** in the address bar.

`127.0.0.1` means your own computer. This is not a publicly hosted website:
clicking the address in GitHub will only work after you start Flask locally.
Use the exact port shown in your terminal: the default command uses **5000**,
not 5001. Closing the terminal or pressing Ctrl+C stops the website.

The development-server warning is expected for this local demo, and pip's
update notice does not mean installation failed. If the terminal shows an
error instead of `Running on ...`, resolve that error before opening the page.

## Using the app

Once the page opens, register a new test account, log in,
and use the navigation bar to create diaries, view or edit your entries, search
for users, and explore settings. Use invented data and a test-only password.
Press Ctrl+C in the terminal to stop the server.

On subsequent runs, activate your virtual environment and run the same Flask
command. Alternatively, `python mydiary.net/application.py` starts the local
server from the repository root. Debug mode is off by default.

## Database and sessions

The first startup creates tables from `schema.sql` in a new database at
`mydiary.net/instance/diary.db`. Later starts preserve your local entries.
Sessions are stored under the same `instance` folder. Both are ignored by Git.
No external database, API key, or pre-existing user account is required.

For isolated tests or another data location, set `MYDIARY_DATA_DIR` to an absolute
directory path before starting the app. It defaults to the app's `instance`
folder regardless of your terminal's working directory. Back up your local
database before changing or removing any data.

## Tests and troubleshooting

From the repository root with dependencies installed:

```bash
python -m unittest discover -s tests -v
```

Tests use temporary databases, not historical or personal entries. They check
local startup and the basic account/diary workflow, not production security.

- Missing module: use the virtual environment's Python and reinstall the requirements.
- Page will not open: confirm Flask is still running and the browser address
  matches the port in the terminal. Use `http://`, not `https://`.
- App not found: run from the repository root and keep the full
  `--app mydiary.net/application.py` argument.
- Existing accounts missing: this is intentional; register a test account in
  the new local database instead of using the historical tracked database.

### Port 5000 unavailable or access denied

If port 5000 is occupied or its browser page says access denied, press Ctrl+C
in the Flask terminal, then start the app on port 5001:

```bash
python -m flask --app mydiary.net/application.py run --port 5001
```

On Windows, use `.venv\Scripts\python.exe` instead of `python` if the environment
is not activated. Wait for `Running on http://127.0.0.1:5001`, leave the terminal
running, and open **http://127.0.0.1:5001**. The browser address must change when
you change the server port.

## Original project description

#### Video Demo: https://youtu.be/HzOB80U7tIE
#### Description: 
##### Paragraph 1 (general overview):
###### What is MyDiary.net? It is a web application developed by Nathan Satyabrata for the final project of CS50x 2021. In MyDiary.net, users can upload diaries, read diaries, edit their diaries or delete it and they can view other people's profiles across the community. Some diaries are meant to be private as it contains their thoughts about experiences within their lives, so I have to respect that by allowing users to privatize their diaries within the settings page of the web app. In addiition to that, they can also view profiles of other people and view information about them regarding their username, account creation date, amount of diaries written and amount of diaries written all time.
##### Paragraph 2 (create.html)
###### The first file I will discuss about is create.html. It is an HTML file that basically allows users to create a diary. It has a total of 6 boxes to fill in which I used bootstrap to modify the aesthetics of the textareas (1 being the title and the 5 other boxes to fill in being the body paragraphs). The HTML file finished off with a button to create their post/diary which will lead them to a page that allows them to view their diaries.
##### Paragraph 3 (edit.html)
###### Edit.html is basically like create.html but only for editing the diary and updating it to perhaps make it look better. It follows the same format as create.html with the same amount of boxes and the style, except users are only updating their diary rather than creating a new one.
##### Paragraph 4 (home.html)
###### Home.html is the home page of MyDiary.net as shown in the title. It is a pretty simple page as I did not have a lot of time to make the website more technologically advanced due to me being on time constraints for my school project. So far the page only has a blob of text greeting the user when they log in and a table that shows 5 different diaries from the community in a randomized order and it refreshes everytime the user refreshes the page.
##### Paragraph 5 (layout.html)
###### This is the backbone of the website basically. Every HTML file basically uses Jinja syntax to extend this file as this basically has the navigation bar and the footer for the page (to give me credits) and basically look more of a website. It has 5 navigation items leading to different areas of the pages with one being a dropdown menu for multiple features like settings and viewing the user's profile.
##### Paragraph 6 (profile.html)
###### This is the profile html file of MyDiary.net. It is a very simple profile picture as I had explained before that I was on a time constraint when making this project. It contains a div class box that contains information about your account like your username, account creation date, the amount of diaries written and the amount of diaries written all time.
##### Paragraph 7 (register.html)
###### Register.html basically allows users to register for an account at MyDiary.net. There are some restrictions and requirements when making an account that I implemented via javascript. For instance some requirements is that your username must be 4-20 characters and that your password must be more than 8 characters long in order to get a strong password.
##### Paragraph 8 (search.html)
###### This html file basically allows users to search up for other users in order to view their profiles and their diaries. It uses a SQL query with a % wildcard to look up for users and if there are no users matching with the search request, then it will return a message saying there are no users. However, if there are users available, then it will return a list of users that have names that are like the search request.
##### Paragraph 9 (settings.html)
###### Settings.html is mainly used for people who want to privatize their diaries, preventing the general public from viewing their diaries. It provides a dropdown menu of tables they either want to make public or private or if they just want to make all diaries private/public, there are buttons allowing them to do so. Additionally, there is a toggle button that allows users to decide whenever they release a diary, whether they want to make it public or private.
##### Paragraph 10  (userdiaries.html)
###### Basically this is the HTML file that allows users to see their OWN diary. Since they are viewing their own diaries, they will have the option to view each and every one of their diary without worry of the creator making it private/public. Additionally, in each row of the table that is shown in the html file, it displays information about the diary whether it is private or public, diary creation date and the title. When the user clicks on the view link, it will take them to the view page to which I will explain next paragraph.
##### Paragraph 11 (view.html)
###### View.html allows users to view the content of the diary they wish to view. It will return the contents of that diary and additionally, IF the user actually created that diary, then it will return a delete and edit button that allows user to either delete or edit (to make changes to their diary) depending on which one they click.
##### Paragraph 12 (viewdiaries.html)
###### This is ALMOST like userdiaries.html, except it will lead users to view other people's diaries. Originally this file was not meant to exist; however, to make things easier, if the user requested to view their diaries via the profile page or the home page, then I would just redirect them to the userdiaries.html to make things easier for me.
##### Paragraph 13 (application.py)
###### The first python file I will be talking about in this report. This is definitely the MOST important file in the whole project. It contains the Flask module which handles all routers within the project and without this file, my whole project would be static.
##### Paragraph 14 (diary.db)
###### Not really a file; however, it is a database that contains data with two tables, the users table and the diaries table. The users table contains information about each user who has registered based on their username, account creation date and other aspects that are shown in the profile.
##### Paragraph 15 (helpers.py)
###### This file contained little code and content because I only utilized it for one function and that was loggedin. It would determine whether the user was already logged in when they made a request to the server; if not, then the program would redirect them back to the login page reprompting them to log in.
##### Paragraph 16 (choices made)
###### I made several design choices when it came to this project. Firstly, I originally planned to have a preview page of the saved changes or when the user created a diary; however, I scrapped that because it also contained a back button which would be complicated to program to send back to the server to gather all data in the preview page and put them back into the input boxes, indicating the user's input. Additionally, I also planned to have the users achieve badges like achievements for how many diaries they made; however, I scrapped that because I was on a time constraint when making this project and making badges are difficult to do and it would be time consuming when storing them in a database, so I decided to not pursue it.
# This was Nathan's CS50 adventure, thank you for having me.
