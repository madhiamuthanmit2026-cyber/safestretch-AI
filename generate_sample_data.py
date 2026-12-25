"""Creates SIMULATED segments and GPS-derived speed records. Not real data."""
import random, pandas as pd
random.seed(7)
N=15
LAT0, LON0 = 21.1000, 79.0000
ctx = {0:("",50),1:("",50),2:("",50),3:("junction",50),4:("village_entry",40),5:("village_entry",40),
       6:("",50),7:("",50),8:("curve",40),9:("curve",40),10:("",50),11:("",50),12:("junction",50),13:("",50),14:("",50)}
seg=[]
for i in range(N):
    c,l=ctx[i]
    seg.append(dict(segment_id=i+1,lat=LAT0+i*0.0009,lon=LON0,context=c,speed_limit=l))
pd.DataFrame(seg).to_csv("data/segments.csv",index=False)
risky={4:22,5:18,8:14,9:12,12:8,3:6}
rows=[]
for s in seg:
    i=s["segment_id"]-1
    for v in range(40):
        night=v%4==0
        base=s["speed_limit"]+risky.get(i,-3)+random.gauss(0,6)+(6 if night else 0)
        rows.append(dict(segment_id=s["segment_id"],vehicle=v,period="night" if night else "day",
            speed_kmh=round(max(15,base),1),harsh_brake=int(random.random()<(0.25 if i in risky else 0.05))))
pd.DataFrame(rows).to_csv("data/speed_records.csv",index=False)
print("Sample data written to data/ (SIMULATED)")
