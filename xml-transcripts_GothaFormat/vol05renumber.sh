#!/bin/bash

outFile=UBW_III_160898_vol05-korr_dlf_fin-000_wz01.xml
rm -f $outFile

while IFS= read line; do
    outLine="$line"
    if echo "$line" |grep 'br number="' >/dev/null; then
        origNumber=$(echo "$line"|cut -d '"' -f2|sed "s,r,,g; s,v,,g")
        myNumber=$(echo "$origNumber"|cut -d '"' -f2|sed "s,^0,,g; s,^0,,g")
        echo "Debug: origNumber: $origNumber"
        echo "Debug: myNumber: $myNumber"
        newNumber=$(( myNumber - 2))
        newNumber=$(printf "%03d" $newNumber)
        echo "Debug: newNumber: $newNumber"
        outLine=$(echo "$line"|sed "s,br number=\"$origNumber,br number=\"$newNumber,g")
        echo "$line"
        echo "$outLine"

    fi
    echo "$outLine" >> $outFile
done < UBW_III_160898_vol05-korr_dlf_fin-000.xml
