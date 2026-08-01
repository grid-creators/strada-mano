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
         Strada-Konkordanz: Querverweise Bildband -> Diaskeué
         Seiten mit @corresp (gesetzt von scripts/inject_links.py)
         bekommen neben der Seitenzahl klickbare Spruenge zur
         Beschreibung im Diaskeué-Band.
         ============================================================ -->

    <xsl:template name="strada-xref-links">
        <xsl:param name="list"/>
        <xsl:variable name="norm" select="normalize-space($list)"/>
        <xsl:if test="$norm != ''">
            <xsl:variable name="first">
                <xsl:choose>
                    <xsl:when test="contains($norm, ' ')">
                        <xsl:value-of select="substring-before($norm, ' ')"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="$norm"/>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:variable>
            <xsl:text> </xsl:text>
            <a class="-strada-xref" href="{$first}"
               style="font-size:80%; padding:0 .4em; border:1px solid #99aabb; border-radius:4px; text-decoration:none; white-space:nowrap;">
                <xsl:text>&#8594; Diaskeu&#233;</xsl:text>
            </a>
            <xsl:call-template name="strada-xref-links">
                <xsl:with-param name="list" select="substring-after($norm, ' ')"/>
            </xsl:call-template>
        </xsl:if>
    </xsl:template>

    <xsl:template match="tei:pb[not(@facs)]">
        <span class="-teibp-pb" lang="en">
            <xsl:call-template name="addID"/>
            <span class="-teibp-pageNum">
                <span class="-teibp-pbNote">
                    <xsl:value-of select="$pbNote"/>
                </span>
                <xsl:value-of select="@n"/>
                <xsl:text> </xsl:text>
            </span>
            <xsl:if test="@corresp">
                <xsl:call-template name="strada-xref-links">
                    <xsl:with-param name="list" select="@corresp"/>
                </xsl:call-template>
            </xsl:if>
        </span>
    </xsl:template>

</xsl:stylesheet>