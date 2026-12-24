# Needs WORK=<folder with venv, models, fonts, vo>. Resumable: finished shots are skipped.
ROOT=$(cd "$(dirname "$0")" && pwd); export ROOT; cd "$WORK"; mkdir -p logs
printf '%s\n' ${SHOTS:-11b 10 09c 04b 04a 03b 03c 01a 01b 01c 02a 02b 02c 03a 05a 05b 05c 05d 05e 05f 05g 06a 06b 07a0 07a1 07a2 07a3 07a4 07b 07c 08a 08b 08c 08d 09a 09b 11a} | TH=2 xargs -P2 -I{} sh -c "[ -f frames/{}/done ] || venv/bin/python $ROOT/src/render.py {} final > logs/{}.log 2>&1"
echo ALLDONE
