# StradaFiles
Digitizing Jacopo Stradas Magnum ac Novum Opus

## Structure of this GIT

We use two branches for now:
    * Development (default for editing!)
    * Master (only for finished edits)
    
Please *work* only within the Development branch.

Master is reserved for finished TEI-XML Files. Do not edit things here.
    
## Directory/Folder structure

This Git repository is devided into three sections:

    * bildbaende
    * diaskeuebaende
    * scripts

(Please notice: Right now the "scripts" sections has no content.)

TEI-XML files will go to either "bildbaende" or "diaskeuebaende" depending on
the type of manuscript. 

In order to be able to see a rendering of a TEI-XML file instantly, we don't
put those XMLs directly underneath "bildbaende" or "diaskeuebaende" we use the
TEI-Boilerplate structure.

TEI Boilerplate is a HTML framework to render TEI-XML files directly inside 
your Webbrowser (Firefox/Chrome/Chromium recommended). Just open a TEI-XML
within the content folder with your Webbrowser to see it. TEI-Boilerplate
Structure looks like this:

```
├── content      <––– This is, where your TEI-XMLs should land
├── css
├── images
└── js

```

So your "Bildband" XMLs go to 

    * 'bildbaende/content'
    
While your our "Diaskeueband" XMLs go to 
    
    * `diaskeuebaende/content`
    
I.e the third Bildband should be 

    * `bildbaende/content/magnum_vol04.xml`
    
... while the second Diaskeueband should be 
    
    * `diaskeuebaende/content/UBW_III_160898_vol2.xml`
    
Please DO NOT EDIT other files from the TEI-Boilderplate framework as those 
are necessary in order to render the TEI-XMLs in your browser.

**Please remember to always work within the Development branch!**

## Strada manuscripts in the MPDL/DLC (Links)

### Bildbaende

    * Multivolume ("Mother"-Volume):
        * https://dlc.mpdl.mpg.de/dlc/viewMulti/escidoc:102426:11

    * Subvolumes:
        * Vol. 01: https://dlc.mpdl.mpg.de/dlc/view/escidoc:102439:4/recto-verso
        * Vol. 02: https://dlc.mpdl.mpg.de/dlc/view/escidoc:104158:3/recto-verso
        * Vol. 03: https://dlc.mpdl.mpg.de/dlc/view/escidoc:104177:3/recto-verso
        * Vol. 04: https://dlc.mpdl.mpg.de/dlc/view/escidoc:104184:2/recto-verso

### Diaskeuebaende

    * Multivolume ("Mother"-Volume):
        * https://dlc.mpdl.mpg.de/dlc/viewMulti/escidoc:102454:3

    * Subvolumes:
        * Vol. 02: https://dlc.mpdl.mpg.de/dlc/view/escidoc:102457:2/recto-verso

## Important Links

### MPDL/DLC Repository

  * https://dlc.mpdl.mpg.de/dlc/myvolumes
    * Login with "TN"


