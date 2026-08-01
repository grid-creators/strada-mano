#!/bin/bash

# Vergibt vorhandenen Dateien einen 4 stelligen Nummer-suffix unter
# Beruecksichtigung der Filename-Endung

# ____ Settings _________________________________________________
endung="webp"
leadingZeros="%06d"
stellenSuffixOrig=4
# _______________________________________________________________

stellenSuffixOrig=$((stellenSuffixOrig + 1))
zaehler=1

#zaehler=0
zuzaehler=0
verso=""

for i in *.$endung; do

    zaehler=$((zaehler + zuzaehler))
    echo Working on $i
    echo "Zaehler: $zaehler"
    baseName=$(basename $i .$endung|rev|cut -c${stellenSuffixOrig}-|rev)
    echo Debug baseName: $baseName
    myZaehler="$(printf "$leadingZeros" $zaehler)"
    # finalName=$(echo "$baseName""_""$myZaehler"".$endung")
    finalName=$(echo "$baseName""_""$myZaehler""$verso"".$endung")
    echo Debug finalName: $finalName
    
    mv -v $i $finalName
    
    if [ "$verso" ==  "" ]; then
        verso="v"
        zuzaehler=0
    else
        verso=""
        zuzaehler=1
    fi
    echo ""
done

# mogrify -verbose -scale 66% -sampling-factor 4:2:0 -strip -quality 50 -interlace JPEG -colorspace RGB -format jpg *.png
