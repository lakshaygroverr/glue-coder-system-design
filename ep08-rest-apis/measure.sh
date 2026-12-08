#!/bin/bash
# Runs every EP08 demo once and prints the real results (used to fill MEASURED.txt).
#   docker run --rm -v ".../ep08-rest-apis:/lab" glue-recorder-apps bash /lab/measure.sh
set -u
cd /tmp && cp /lab/main.py /lab/shop.py .
pip install -q "fastapi[standard]" 2>&1 | tail -1
python3 -c "import fastapi,pydantic;print('fastapi',fastapi.__version__,'pydantic',pydantic.__version__)"
fastapi run main.py --host 127.0.0.1 --port 8000 >/tmp/api.log 2>&1 & sleep 5
A=http://127.0.0.1:8000; J='-H Content-Type:application/json'
c() { echo "--- $*"; curl -s -i -w '\n[%{http_code} %{time_total}s]\n' "$@" | grep -iv '^date\|^server' ; }
c $A/cars
c -X POST $A/cars $J -d '{"model":"Neon Coupe","color":"pink"}'
c $A/cars/1
c -X PUT $A/cars/1 $J -d '{"model":"Neon Coupe","color":"gold"}'
c -X DELETE $A/cars/1
c -X DELETE $A/cars/1
c $A/cars/99
c -X POST $A/cars $J -d '{"model":"Tank"}'
c -X POST $A/cars $J -d '{"color":"red"}'
c -X DELETE $A/cars
echo "=== idempotency"
c -X PUT $A/wanted-level $J -d '{"stars":5}'
c -X PUT $A/wanted-level $J -d '{"stars":5}'
c -X PUT $A/wanted-level $J -d '{"stars":0}'
c -X POST $A/crimes
c -X POST $A/crimes
c -X POST $A/cars $J -d '{"model":"Police Cruiser"}'
c -X POST $A/cars $J -d '{"model":"Police Cruiser"}'
c $A/cars
c -X POST $A/cars $J -H 'Idempotency-Key: order-777' -d '{"model":"Beach Buggy"}'
c -X POST $A/cars $J -H 'Idempotency-Key: order-777' -d '{"model":"Beach Buggy"}'
c $A/cars
c -X POST $A/cars $J -d '{"model":"Neon Coupe"}'
curl -s -o /dev/null -w 'openapi %{http_code}\n' $A/openapi.json
echo "=== wikipedia"
W=https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Grand_Theft_Auto_VI/daily/20261101/20261120
curl -s -A GlueCoderDemo/1.0 -w '\n[%{http_code} %{time_total}s]\n' $W | python3 -c "import sys,json;t=sys.stdin.read();d,_,s=t.rpartition('\n[');[print(i['timestamp'][:8],i['views']) for i in json.loads(d)['items']];print('['+s)"
curl -s -A GlueCoderDemo/1.0 -w '\n[%{http_code} %{time_total}s]\n' https://en.wikipedia.org/api/rest_v1/page/summary/Grand_Theft_Auto_VI | head -c 900; echo
echo "=== shop"
python3 shop.py & sleep 1
curl -s -X POST -d x=1 127.0.0.1:7100/checkout | grep -o 'Order #[0-9]*\|charged so far: [$0-9,]*'
curl -s -X POST -d x=1 127.0.0.1:7100/checkout | grep -o 'Order #[0-9]*\|charged so far: [$0-9,]*'
