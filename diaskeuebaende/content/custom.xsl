<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    version="1.0" 
    xmlns:eg="http://www.tei-c.org/ns/Examples"
    xmlns:tei="http://www.tei-c.org/ns/1.0" 
    xmlns:xd="http://www.oxygenxml.com/ns/doc/xsl"
    xmlns:exsl="http://exslt.org/common"
    xmlns:msxsl="urn:schemas-microsoft-com:xslt"
    xmlns:fn="http://www.w3.org/2005/xpath-functions"
    extension-element-prefixes="exsl msxsl"
    xmlns="http://www.w3.org/1999/xhtml" 
    xmlns:html="http://www.w3.org/1999/xhtml" 
    exclude-result-prefixes="xsl tei xd eg fn #default">
    
    <!-- import teibp.xsl, which allows templates,
         variables, and parameters from teibp.xsl
         to be overridden here. -->
    <xsl:import href="teibp.xsl"/>

    <!-- ============================================================
         Strada-Konkordanz: Backlinks Diaskeué -> MANO (Bildband)
         Die MANO-ID-Verweise (gesetzt von scripts/inject_links.py)
         tragen in @cRef den Anker der Bildband-Seite (mano-vNN-fFOL)
         und in @target die ThULB-Bild-URL. Zusaetzlich zum Bild-Link
         wird ein Sprung in die Bildband-XML-Ansicht gerendert.
         ============================================================ -->

    <xsl:template match="tei:ref[@target and starts-with(@cRef, 'mano-v')]" priority="100">
        <a href="{@target}">
            <xsl:apply-templates/>
        </a>
        <xsl:variable name="vol" select="substring-before(substring-after(@cRef, 'mano-v'), '-f')"/>
        <xsl:text> </xsl:text>
        <a class="-strada-xref"
           href="{concat('../../bildbaende/content/magnum_vol', $vol, '.xml#', @cRef)}"
           style="font-size:80%; padding:0 .4em; border:1px solid #99aabb; border-radius:4px; text-decoration:none; white-space:nowrap;">
            <xsl:text>&#8594; Bildband-XML</xsl:text>
        </a>
    </xsl:template>

</xsl:stylesheet>