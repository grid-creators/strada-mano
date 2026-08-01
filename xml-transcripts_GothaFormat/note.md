# Notes for "Gotha/Erfurt"-Format XML Transcrips

**Wolfram Zieger, science + computing**

## Removing UTF-8 BOM in Bash

```
sed '1s/^\xEF\xBB\xBF//' < UBW_III_160898_vol05-korr_dlf_fin-000_wz01.xml > UBW_III_160898_vol05-korr_dlf_fin-000_wz02.xml 
sed '1s/^\xEF\xBB\xBF//' < UBW_III_160898_vol04-_korr_dlf7185-000.xml > UBW_III_160898_vol04-_korr_dlf7185-000_wz01.xml

```

## Make Unix Linebreaks out of Windows Linebreaks in Bash

```
dos2unix -n UBW_III_160898_vol05-korr_dlf_fin-000_wz02.xml  UBW_III_160898_vol05-korr_dlf_fin-000_wz03.xml
dos2unix -n UBW_III_160898_vol04-_korr_dlf7185-000_wz01.xml UBW_III_160898_vol04-_korr_dlf7185-000_wz02.xml

```

