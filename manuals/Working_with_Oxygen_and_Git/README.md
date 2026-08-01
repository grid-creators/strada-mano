# Working with Oxygen and Git


## Content

- [Working with Oxygen and Git](#working-with-oxygen-and-git)
  - [Content](#content)
  - [About this document](#about-this-document)
  - [Getting the idea: Overview](#getting-the-idea-overview)
  - [Making Oxygen ready to use git](#making-oxygen-ready-to-use-git)
    - [Overview](#overview)
    - [Installing the "Git-Support"-Addon step by step](#installing-the-%22git-support%22-addon-step-by-step)
    - [Creating a new Oxygen Project to use our Strada Git Repository](#creating-a-new-oxygen-project-to-use-our-strada-git-repository)
      - [The Idea](#the-idea)
      - [Getting the project up step by step](#getting-the-project-up-step-by-step)
  - [Using Oxygen with Git for your daily routine](#using-oxygen-with-git-for-your-daily-routine)
    - [Overview](#overview-1)
    - [In detail](#in-detail)
  - [FAQ - Frequently Asked Questions](#faq---frequently-asked-questions)

## About this document

Please notice:

Depending on the license you've got, you may end up with multiple Oxygen tools,
like "Oxygen XML Author", "Oxygen XML Developer", or "Oxygen XML Editor".
We recommend to use "***Oxygen XML Editor***" although all the mentioned other
tools would have the same functionality regarding the Git integration.

Also: Screenshots shown here are using the German Language version of Oxygen,
while all "in text" explanations regarding navigating the application will
be for the English User Interface. This way you may have a chance to sort
out what's going on in the screenshots even as a non German.

## Getting the idea: Overview

When working with Git the usual workflow is:

**PULL → EDIT → COMMIT → PUSH**

  1) **PULL** last changes from Git repository (internet) to get
     up to date
  2) **EDIT** one or multiple files locally
  3) **COMMIT** your changes from the last edits from one or 
     multiple files → this will update your ***local*** repository
     (you may collect multiple commits)
  4) **PUSH** your commit(s) to the Git repository on the internet

*Notice: Internet access has to be available for step 1) and 4) .*

When working with Oxygen your Git settings are stored within ***Project***-
Files, more exactly, within ".xpr" files. So for Oxygen there is... 

  0) **Open** your project file

## Making Oxygen ready to use git

### Overview

To make oxygen be able to handle Git, you've got to install the "Git-Support"-
add on. This step has to be done **only once** – after this your Oxygen is
"Git aware" – so to say.

### Installing the "Git-Support"-Addon step by step

Open Oxygen Editor and go to "Help" → "Install new add-ons...":

![screenshot](Screenshot_20190513_111449.webp)

A new window "Install new add-ons" will appear. From the pulldown menu "Show 
add-ons" select "Default update site...":

![screenshot](Screenshot_20190513_111756.webp)

From the now appearing list of add-ons select "Git Support" like a pro:

![screenshot](Screenshot_20190513_111834.webp)

Accept the license (the widely established Apache license in use here is a quite
unlimited license and suitable even for enterprises and of course for
educational institutions).

![screenshot](Screenshot_20190513_111911.webp)

And finally restart Oxygen Editor.

![screenshot](Screenshot_20190513_111933.webp)


### Creating a new Oxygen Project to use our Strada Git Repository

#### The Idea

As handled in most code editors and IDEs: An Oxygen project stores information
about... your project... like
  * folders where you store your code (for us: mostly XML, RNG and XSLT Files).
  * Git repository information
  * not much more

So when you open a project File, you immediately see all relevant folders and
anything Git related is already there.

In other words: To have our Git repository information like its URL and your
login name/password at hand we have to create a project.
When we later load that project, all those settings will be there. 
So this is a one-shot thing. Like the add-on installation you do it once and
never again.

Please notice: You've got to have your github login prepared. Also access to
the Strada-Files repository is already given to your corresponding github user.

#### Getting the project up step by step

Create an empty folder:

At first something we haven't a screenshot for. Please create an empty folder
with your file manager. Somewhere project related (if you do not have a
project folder for now, create a project folder first and then within this
project folder create another empty folder). Call that empty folder 
something like "strada-git-files" or whatever makes sense to you considering 
that this folder will later hold our "collective" Strada files and will be
connected to our strada git repository.

I will refer to this folder as "**strada-git-files**" folder from now on.

Folder structure should look something like this:

```
...
└── strada_project
     └── strada-git-files
```


Open Oxygen Editor and choose "Project" → "New Project"_
![screenshot](Screenshot_20190513_113029.webp)

**Attention!!** You will be asked, where to save the project (it is just a
single file containing information about your project like relevant folders and
Git  settings).

**DO NOT SAVE THE THE PROJECT FILE WITHIN THE FRESHLY CREATED "strada-git-files"-FOLDER!** . No! No! No! Save
it one level above (I'd recommend that) or where ever you want (as long as you 
are able to find it later). As one level above the "Strada_Project"-folder
is expected that folder would be a perfect choice.

Why? This project file would become part of the git repository itself, giving
your login credentials to others this way and even may interfere with other git committers which may have done the same error. 

**Remember: The Project File has to stay OUTSIDE the git repository** (something 
your "strada-git-files"-folder will represent later, so – I cannot state this
enough – do not save it inside this folder.)

Let's call the project "**strada_git**" then.

Now if you look at the bottom left corner of Oxygen, a "Project" tab
should be selected. In the left column of Oxygen above that tab right on top there should now be a "strada_git" entry and below the folder,
where it's stored. If there is no folder directly underneath "strada_git" shown, right click on "strada_git" and select "Add folder".

Again - do not add the empty folder which shall become the premium git
folder here ("strada-git-files") but the parent folder one level above. 

![screenshot](Screenshot_20190513_113221.webp)

Now take a look at the bottom left corner of your Oxygen Editor. There 
should be three "tabs":

  * Project (should be selected for typical day work)
  * Open/Find Resource
  * Git Staging

Select the red "**Git Staging**" tab. In case it's missing reattach it
by selecting "Window" → "Show View" → "Git Staging".

![screenshot](Screenshot_20190513_113250.webp)

It will immediately ask whether it's okay to add a git repository to 
the project. Select "Yes".

![screenshot](Screenshot_20190513_113323.webp)

In the upper area of the git tab column click the "+" 

![screenshot](Screenshot_20190513_113405.webp)

Now please enter the known Github repository URL address...

   * https://github.com/Wolf-Z/StradaFiles.git

... and select the "Development" branch instead of the "master" branch.

*Notice: If you select the github webpage https://github.com/Wolf-Z/StradaFiles
you may click on the green "clone or download" button to get the valid https
git URL address. Even without this guide.*

BTW: Somewhere during this process you'll be asked for user name
and password. There are no screenshots about this for now but
enter the email address you use at github and your password 
(or your github username - I am not sure right now). It should
be ok to save those credentials – else you'll be asked over and over
again.

![screenshot](Screenshot_20190513_113554.webp)

As destination directory finally select your empty "strada-git-files"-folder
we created during the start of this chapter. 

![screenshot](Screenshot_20190513_113637.webp)

This will pull all relevant files
from github into that folder. If there isn't much to see you surely missed to 
change into the Development branch (see above).

![screenshot](Screenshot_20190513_133927.webp)

## Using Oxygen with Git for your daily routine

### Overview

The mechanics for your daily git routine would be:

  * Pull latest changes from git
  * Edit one or more XML files
  * commit your changes (your "staging files")
  * Push your changes

### In detail

When your start your Oxygen session, select the tab with the red Git icon at the
bottom left. On top of the left (tabbed) column there are some blue icons now:

  * "+" (not of interest anymore)
  * "↑" (Push to Git)
  * "↓" (Pull from git)
  * that blue branch icon (change branch)

We want to draw the latest changes our colleges did meanwhile. So we press
"↓" to pull them from Git. 

By the way: If you wait some minutes after starting Oxygen you may notice the
(very) small digit near the Pull-Arrow (also shown in the screenshot below):
That's the number of commits others did while you where offline/away from this
Git repository. 
Oxygen updates this number then and when so you are more safe to use the "Pull"
Arrow anyway and not to rely on that number (it might not update in time!).

After that you may change back to the "Project" tab on the bottom left.

![screenshot](Screenshot_20190513_170151.webp)

Now you may edit your XML representation of a book. Or more than one XML.
Just as you would do anyway.

When you feel that you did a bunch of significant changes to one ore more
XML files you may "commit" your changes. For that again change to the tab with
the red Git icon on the bottom left.

In the "Git staging" area of the left side view all files you did edit since 
your last commit will appear. All files you want to include into the commit you
plan should be selected. Usually that will be ***all*** files you edited, so
just press "Stage all" (in German "Alle vormerken").

![screenshot](Screenshot_20190513_135200.webp)

Now your selected "staged" files will appear in the middle of the left side
pane. 

It's time now to phrase a clear submit message. Please notice that there are
standards for a correct submit message. The first line should contain a 
summary with maximum 50 chars. If you have to say more about your changes
leave an empty line and then use an "explaining" text with maximum 72 chars
per line.

Example for a correct submit message

```
A summary as headline with not more than 50 chars

After an empty line there may be more explaining text with up to 72
chars per line.
```

*Notice: There is no char counter in Oxygen, so you cannot really see at which
column you are when writing a commit message. Don't worry. All will work even
if you are slightly above the 50char limit for the headline. The idea behind
those limits is to be able to provide a compact list view of the latest commits;
nothing more. This however is a very useful function you don't want to sabotage!*

![screenshot](Screenshot_20190513_135524.webp)

Now your changes are stored in your private Git inside your "strada-git-files"
folder. For your private pleasure so to say.

To get them "upstream" (yes, that is the correct wording for the Git repository
on the internet), you've got to push them to Git.

To do so, press the blue "Push" button on top of the left side pane in the "Git
staging" tab. There should be a small digit number showing how many commits of
yours are waiting to be pushed.

![screenshot](Screenshot_20190513_135831.webp)

## FAQ - Frequently Asked Questions

I pulled the latest changes from git and now there is a conflict with one of
my files because someone changed something.

  * Generally - please do not try to work at the same file at the same time with
    multiple colleges. Of course this is seriously NO PROBLEM for git, however
    it needs to be dealt with in ways which are not beginner level anymore
    especially for people that don't do IT projects every day.
  * So what to do in this case: ToDO!

My commit wasn't accepted because someone else edited this file before me.

  * Generally - please do not try to work at the same file at the same time with
    multiple colleges. Of course this is seriously NO PROBLEM for git, however
    it needs to be dealt with in ways which are not beginner level anymore
    especially for people that don't do IT projects every day.
  * So what to do in this case: ToDO!


