#!/bin/bash
# Construye la web: textos (generator/) -> vistas previas (dist/) -> web para publicar (deploy/ y deploy.zip)
set -e
cd "$(dirname "$0")"
python3 generator/make_body.py src/body.html >/dev/null && rm -f src/body.html.es.json
python3 build.py | tail -1
python3 build_mobile.py >/dev/null
python3 work/seo_meta.py >/dev/null
python3 deploy.py | tail -1
