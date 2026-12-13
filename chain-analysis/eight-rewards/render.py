from audit import *
byheight={r["mined_height"]:r["spend_txid"] for r in late.values()}
inputs={march["transactions"][tx]["h"]:i for tx,i in ids.items()}
data=[[h,v[h],inputs.get(h),h in signed,byheight.get(h)] for h in sorted(combined)]
(P/'Eight-Rewards.html').write_text((P/'report.template').read_text().replace('DATASET',json.dumps(data)).replace('COUNTERS',json.dumps(v[32247:32261])))
