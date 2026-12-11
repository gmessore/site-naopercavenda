#!/bin/sh
# Atualiza www.naopercavenda.com.br a partir do GitHub (gmessore/site-naopercavenda).
# Roda no cron da HostGator a cada 15 minutos. Copia só a pasta site/ do repositório
# (blog/, para/, img/, sitemap.xml, llms.txt). Não apaga nada no servidor e não mexe
# na página inicial (index.html), que continua sendo editada direto no servidor.
H=/home2/eadhea11
DEST=$H/naopercavenda.com.br
TMP=$H/.deploy-naopercavenda
rm -rf "$TMP" && mkdir -p "$TMP" || exit 1
curl -fsSL https://github.com/gmessore/site-naopercavenda/archive/refs/heads/main.tar.gz -o "$TMP/site.tgz" || { rm -rf "$TMP"; exit 1; }
tar -xzf "$TMP/site.tgz" -C "$TMP" --strip-components=1 || { rm -rf "$TMP"; exit 1; }
[ -f "$TMP/site/blog/index.html" ] || { rm -rf "$TMP"; exit 1; }
rm -f "$TMP/site/index.html"
cp -R "$TMP/site/." "$DEST/"
date > "$H/.deploy-naopercavenda-ultima.txt"
rm -rf "$TMP"
