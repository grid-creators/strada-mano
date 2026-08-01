# Working with Visual Studio Code and Git

This manual refers the private GWDG Gitlab repository

  * https://gitlab.gwdg.de/p.djansen/strada-mano

However it may easily adapted to other git repositories.

## Content

- [Working with Visual Studio Code and Git](#working-with-visual-studio-code-and-git)
  - [Content](#content)
  - [About this document](#about-this-document)
  - [What you need to make this Working](#what-you-need-to-make-this-working)
  - [Getting the idea: Overview](#getting-the-idea-overview)
  - [Making Visual Studio Code ready to use git](#making-visual-studio-code-ready-to-use-git)
  - [Creating a new Workspace to use our Strada Git Repository](#creating-a-new-workspace-to-use-our-strada-git-repository)
    - [The Idea](#the-idea)
    - [Getting the Workspace with git support up step by step](#getting-the-workspace-with-git-support-up-step-by-step)
      - [Step 1: Before the Workspace thing: Create an empty folder:](#step-1-before-the-workspace-thing-create-an-empty-folder)
      - [Step 2: Create the workspace](#step-2-create-the-workspace)
      - [(Step 3: Probably OPTIONAL: Add your git user data)](#step-3-probably-optional-add-your-git-user-data)
      - [Step 4: Add our git repository](#step-4-add-our-git-repository)
      - [Step 5: Changing the branch from "master" to "development" if necessary](#step-5-changing-the-branch-from-%22master%22-to-%22development%22-if-necessary)
  - [Using Visual Studio Code with Git for your daily routine](#using-visual-studio-code-with-git-for-your-daily-routine)
    - [Overview](#overview)
    - [In detail](#in-detail)
      - [Step 1: Pull (get the latest changes from your colleagues)](#step-1-pull-get-the-latest-changes-from-your-colleagues)
      - [Step 2: Edit whatever you want](#step-2-edit-whatever-you-want)
      - [Step 3: Commit (give all your changes a name)](#step-3-commit-give-all-your-changes-a-name)
      - [Step 4: Push (make your colleagues aware of your changes)](#step-4-push-make-your-colleagues-aware-of-your-changes)
  - [FAQ - Frequently Asked Questions](#faq---frequently-asked-questions)
    - [I have the right login/password combination but it won't be accepted](#i-have-the-right-loginpassword-combination-but-it-wont-be-accepted)
    - [I pulled the latest changes from git and now there is a conflict with one of my files because someone changed something](#i-pulled-the-latest-changes-from-git-and-now-there-is-a-conflict-with-one-of-my-files-because-someone-changed-something)
    - [My commit wasn't accepted because someone else edited this file before me.](#my-commit-wasnt-accepted-because-someone-else-edited-this-file-before-me)
    - [Every Git-Sync Operation (push, pull) leads to multiple username/password prompts](#every-git-sync-operation-push-pull-leads-to-multiple-usernamepassword-prompts)
    - [I see there is a lot of extensions for VScode. Any recommendations?](#i-see-there-is-a-lot-of-extensions-for-vscode-any-recommendations)

## About this document

This document will cover working with Visual Studio Code
(open source edition) using a GWDG Gitlab Account with a
web-based login.
While it would be a bit of more secure to use a SSH-
based login; the work required to setup your key-pair and
a Key-Agent - especially under Windows - would be too much
at least for beginners.
However if you are firm with such things and furthermore
using a Linux- (or Mac with brew-) client you probably
already know how to work with this - so for advanced
users I recommend using SSH-Logins.

## What you need to make this Working

Independent of using either Windows, Mac or Linux you'll need:

  * git
    * https://git-scm.com/
  * Visual Studio Code
    * https://code.visualstudio.com/

Use the download links from those web pages to install both.

On Mac you may use "brew" (if you are familiar with this concept) and on Linux
your distributions package manager instead.



## Getting the idea: Overview

When working with Git the usual workflow is:

**PULL → EDIT → COMMIT → PUSH**

  1. **PULL** last changes from Git repository (internet) to get
     up to date
  2. **EDIT** one or multiple files locally
  3. **COMMIT** your changes from the last edits from one or
     multiple files → this will update your ***local*** repository where your
     commits are prepared for being pushed (you may collect multiple commits)
  1. **PUSH** your commit(s) to the Git repository on the internet

*Notice: Internet access has to be available for step 1) and 4) .*

When working with Visual Studio Code your Git settings are
technically stored within a hidden ".git" directory underneath
the folder you use for Git works.

But all the workflows in VScode are stored in "Workspaces" (similar to
"Projects" in Visual Studio Code), and your Git Folder is added to a
"Workspace", the very first step will always be

  0) **Open** your workflow file

## Making Visual Studio Code ready to use git

Support is already build in - nothing to do here.

## Creating a new Workspace to use our Strada Git Repository

### The Idea

As handled in most code editors and IDEs: An Visual Studio Code workspace stores
information about your project, like
  * folders where you store your code (for us: mostly XML, RNG and XSLT Files).
  * Git repository information
  * not much more

So when you open a workspace, you immediately see all relevant folders and
anything Git related is already there.

In other words: To have our Git repository information like its URL and your
login name/password at hand we have to create a workspace.
So this is a one-shot thing. Do it once and never again.

Please notice: You've got to have your GWDG-Gitlab login prepared. Also access to
the Strada-Files repository is already given to your corresponding Gitlab user.

### Getting the Workspace with git support up step by step

There are two simple approaches here: Creating an empty workspace and add a
Git repository. Or just open a Git repository and just save it as workspace.
We try the first approach: Creating an empty workspace where we will add our
Git repo.


#### Step 1: Before the Workspace thing: Create an empty folder:

At first something we haven't a screenshot for. Please create an empty folder
with your file manager. Somewhere project related (if you do not have a
project folder for now, create a project folder first and then within this
project folder create another empty folder). Call that empty folder
something like "strada-git-files" or whatever makes sense to you considering
that this folder will later hold our "collective" Strada files and will be
connected to our Strada git repository.

I will refer to this folder as "**strada-git-files**" folder from now on.

Folder structure should look something like this:

```
...
└── strada_project_gwdg
     └── strada-git-files
```

#### Step 2: Create the workspace

Start  Visual Studio Code Editor and **close all tabs(!!)** (you may only keep
the "Welcome"-Tab - but even this isn't necessary at all) and if any workspace is
still open (visible on the title bar of the VScode Window) **close any open
workspace** ("File" → "Close Workspace") and choose

  * "File" → "Save Workspace As..."_

![screenshot](Screenshot_20190513_151953.png)

**Attention!!** You will be asked, where to save the workspace file (it is just
a single file containing information about your project like relevant folders
and Git settings).

**DO NOT SAVE THE THE WORKSPACE FILE WITHIN THE FRESHLY CREATED
"strada-git-files"-FOLDER!** . No! No! No! Save it one level above (I'd
recommend that) or where ever you want (as long as you  are able to find it
later). As one level above the "Strada_Project_GWDG"-folder is expected that folder
would be a perfect choice.

Why? This Workspace file would become part of the git repository itself, giving
your login credentials to others this way and even may interfere with other git
committers which may have done the same error.

**Remember: The Workspace File has to stay OUTSIDE the git repository**
(something your "strada-git-files"-folder will represent later, so – I cannot
state this enough – do not save it inside this folder.)

Let's call the workspace "**strada_git**" then.

#### (Step 3: Probably OPTIONAL: Add your git user data)

**Might be the most complicated part of the installation but it seems to be optional!**

**NOT TESTET WITH GWDG GITLAB! USE THE TOKEN METHOD INSTEAD (see FAQ)!**

So you might to skip ahead to step 4.

Please open a Terminal Window by selecting

  * Terminal → New Terminal

The terminal should now appear in the center bottom area. Please enter the
following commands inside the Terminal:

```
git config --global user.email "your.users@email.account_used_to_register_at_GitLab"
git config --global user.name "your_Gitlab_username"
```

![screenshot](Screenshot_20190513_165509.png)

*Notice 1: The screenshot shows also a password command - DO NOT COPY THIS - it
will not be used anyway (in HTML based git workflows).*

*Notice 2: Neither mail- nor user name will not be used when you synchronize
git commits. Nevertheless VScode will complain, if you didn't do this.*

**Please close your terminal now.** It won't be needed any longer.


#### Step 4: Add our git repository

Press "STRG" + "Shift" + "P" (all together at the same time but in this order).

A new input line will appear at the top of the VScode window.

Start entering ```git``` and a selection of git commands will be suggested.

Choose ```Git: Clone```.

![screenshot](Screenshot_20190513_152952.png)

Now it will ask for a repository URL.

Enter
  * ```https://gitlab.gwdg.de/p.djansen/strada-mano.git```

here.

![screenshot](Screenshot_20190513_153215.png)

You'll be asked now, where to clone the repository data into - you choose
the ```strada-git-files```-folder we've just created in Step 1 one level
underneath your project folder.

![screenshot](Screenshot_20190513_153342.png)

It will now for username and password (sometimes even repeatedly) - enter
the email address your GWDG-Gitlab Account is associated with or your gitlab users
nickname and your Gitlab password.

![screenshot](Screenshot_20190513_153450.png)

**ATTENTION! If your password does not work, look at the "FAQ"-Section. You have
to create a TOKEN instead!**

After some seconds pay attention to the bottom right corner of your VScode
window. When it will ask you to add this cloned repository to your current
workspace you will answer yes - "Add to Workspace".

![screenshot](Screenshot_20190513_154734.png)

*Notice: If you select the GWDG-Gitlab webpage https://gitlab.gwdg.de/p.djansen/strada-mano
you may click on the green "clone or download" button to get the valid https
git URL address. Even without this guide.*


#### Step 5: Changing the branch from "master" to "development" if necessary

Now take a look at the bottom left corner of your Visual Studio Code Editor. There
should be the typical "branched Git"-Icon followed by a term. It should by default
read "development", which means, you are already in the correct branch - the
Development branch.

If it shows "master" instead - proceed:

The master branch is not meant to be worked in - we have to change that as
follows:

Click on the "master branch"-icon on the bottom left and choose
"origin/Development" (the menu for that will appear in the upper center
position).

![screenshot](Screenshot_20190513_154903.png)

This will finally pull all relevant files from the GWDG Gitlab.

When done correctly the bottom left will show "Development" instead of "master"
now.

## Using Visual Studio Code with Git for your daily routine

### Overview

The mechanics for your daily git routine would be:

  * Pull latest changes from git
  * Edit one or more XML files
  * commit your changes (your "staging files")
  * Push your changes

### In detail

#### Step 1: Pull (get the latest changes from your colleagues)

When your start your Visual Studio Code session, load your workspace (if it is
not already there) and click the "Synchronize"-icon on the bottom left.

![screenshot](Screenshot_20190614_134637.png)

Notice: Clicking on this "Synchronize"-Icon actually triggers a combined
"Pull/Push" command - which is useful if you i.e. forgot to push your latest
changes the day before. Normally you've got your latest changes already pushed
so what actually happens here is simply a "Pull" - just what we want.

**That's why VScode will ask for username and password twice here!** Please look
into the FAQ section further down this document to learn how to lower the hassle
of VScode asking for passwords.

#### Step 2: Edit whatever you want

Now you may edit your XML representation of a book. Or more than one XML.
Just as you would do anyway.

#### Step 3: Commit (give all your changes a name)

When you feel that you did a bunch of significant changes to one ore more
XML files you may "commit" your changes.

To do this, click on the "Git"-Icon on the left vertical Icon-Pane which already
should show a bluish number which represents the number of changed files since
your last pull (see step 1).

In the left side pane there is a category **"changes"** showing with a specific
list of all the files you've edited/changed since the last pull.

![screenshot](Screenshot_20190513_155405.png)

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

*Notice: There is no char counter in Visual Studio Code, so you cannot really
see at which column you are when writing a commit message. Don't worry. All will
work even if you are slightly above the 50char limit for the headline. The idea
behind those limits is to be able to provide a compact list view of the latest
commits; nothing more. This however is a very useful function you don't want to
sabotage!*

![screenshot](Screenshot_20190513_155559.png)

Press STRG + Enter at the same time or click the little check mark above the
text field... and VScode will ask you if it's okay to ship this commit to your
staging area - which may be imagined as a "waiting room" for the push command.

And yes - of course you want that (so either click "Always" and this question
wont appear again - or click "Yes" if you are very anxious person ;) )

![screenshot](Screenshot_20190513_155626.png)

*Notice: You can collect multiple submits into your staging area!*

#### Step 4: Push (make your colleagues aware of your changes)

Now your changes are stored in the "Staging area". As already said here, this
can be imagined as a waiting room for all the commits which want to be pushed
to the real Git.

So: To get them "upstream" (that is the correct wording for the Git
repository on the internet), you've got to push them to Git.

To do that, press the blue "Synchronize" button on the bottom left. There should
be a small digit number indicating how many commits of yours are waiting to be
pushed.

![screenshot](Screenshot_20190613_114046.png)
![screenshot](Screenshot_20190613_115112.png)

*Notice: If you still wonder, why you'll be asked twice for your users
credentials here, look into the FAQ section further down.*

## FAQ - Frequently Asked Questions

### I have the right login/password combination but it won't be accepted

That is a bug in gitlab which you can prevent by creating a secret "token" for
your user and use this token instead.

Visit The GWDG Gitlab Page i.e. https://gitlab.gwdg.de/p.djansen/strada-mano .

Click on you **users avatar icon** on the top right and choose **Settings**.

On the following page go on the left menu pane to **"Access tokens"** .

Here you will have the opportunity to create a token which will be used from this
moment for pure Git operations as a password replacement.

Notice that **this token will only show once and never again!** So it is a
very good idea to save it somewhere where you cannot forget it.

How to do that?

  * Give your token a name, like **GWDG_Token**
  * Give it some years until it expires (like 2030)
  * tick all permission boxes on
  * and create it - as shown in the screenshot below:

  ![screenshot](Screenshot_20190722_154543-or8.png)

Now your new Token appears. Do copy it somewhere where you (and only you) can
access it.

  ![screenshot](Screenshot_20190722_154703-or8.png)

Use this as password from this moment in Visual Studio Code (or in Oxygen or
on git command line for that matters) - not in combination with your email address
but your Gitlab users "nickname".



### I pulled the latest changes from git and now there is a conflict with one of my files because someone changed something

  * Generally - please do not try to work at the same file at the same time with
    multiple colleges. Of course this is seriously NO PROBLEM for git, however
    it needs to be dealt with in ways which are not beginner level anymore
    especially for people that don't do IT projects every day.
  * So what to do in this case: ToDO!

### My commit wasn't accepted because someone else edited this file before me.

  * Generally - please do not try to work at the same file at the same time with
    multiple colleges. Of course this is seriously NO PROBLEM for git, however
    it needs to be dealt with in ways which are not beginner level anymore
    especially for people that don't do IT projects every day.
  * So what to do in this case: ToDO!

### Every Git-Sync Operation (push, pull) leads to multiple username/password prompts

This is quite easily solvable.

Open your file manager (i.e. Windows file explorer) and navigate to your
"strada-git-files" Folder. There is a most of the times hidden sub folder
called "```.git```"  (be sure to make hidden files visible) - and notice the
dot in front of it.

So you should find it here:

```
...
└── Strada_Project_GWDG
     └── strada-git-files
          └── .git
```
In this ```.git``` folder there is a file ```config```.
Open it with an editor - you may use VScode for that.

You'll find a text file with categories organized in [brackets] with some
specific settings for each category. Look for the category [remote "origin"]
and look for the line which starts with ```"url = "```.

The line should end with ```https://gitlab.gwdg.de/p.djansen/strada-mano.git``` and
this is the term we're gonna change:

Replace
  * ```https://gitlab.gwdg.de/p.djansen/strada-mano.git```

with
  * ```https://YourUsername:YourPassword@https://gitlab.gwdg.de/p.djansen/strada-mano.git```


*For username do NOT use your mail address but your gitlab "nickname".*

And save.

That's it.

![screenshot](Screenshot_20190613_121229.png)

Notice: Everyone with access to your computer or file-system would
be able to read your password this way (at least if this person knows
where to look for it). If that is not fine for you then skip the password part
and change the URL like this instead:

* ```https://YourUsername@https://gitlab.gwdg.de/p.djansen/strada-mano.git```

VScode will now ask for your password every time (mostly twice) but at least you
do not have to enter your username.


### I see there is a lot of extensions for VScode. Any recommendations?

Yes.

But none of those extensions is in any way critical. It's "nice to have" stuff,
nothing less, nothing more.

In short I'd recommend:

  * GitLens - Git supercharged
  * XML(by RedHat)

**GitLens** makes it very comfortable to show differences between file versions.
Also it contains a nice commits viewer.

But please don't use it for any pull/push operations if you are unsure what to
do. The build in Git Support is fine enough for this and its use is covered
within this document.

**XML (by Redhat)** helps for on the fly XML Editing in various ways.
Unfortunately it doesn't help verifying using RNG Schemata as utilized in our
case, but it is still a nice addition.

**To install** click that "nested squares" Icon on the left vertical icon bar,
search for "XML" and "GitLens", and click "install" at the correct findings.
