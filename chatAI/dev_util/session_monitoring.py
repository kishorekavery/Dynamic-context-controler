import os
from pathlib import Path
import datetime

root = "E:/chatbot_Prod/"
bot = "covid19integrated"

#constatns
memory_path = root + "/va_memory/memory/"
sessions_path = memory_path+ bot + "/sessions"

paths = sorted(Path(sessions_path).iterdir(), key=os.path.getmtime, reverse=True)

y=2020
m=5
d=3

def get_session_status(y,m,d):
    summary_data_len=[]
    for fol in paths:
        t = os.path.getatime(fol); #print(t)
        mt = datetime.datetime.fromtimestamp(t); #print(mt)
        md = mt.date(); #print(md)
        if md == datetime.datetime(y,m,d).date():
            summary_data = open(str(fol)+"/session_summary.txt","r").read()
            l = len(summary_data.strip())
            if l == 0: print(fol)
            summary_data_len.append(l)
        #break
    
    f = summary_data_len.count(0)
    t = len(summary_data_len)
    out1 = str(f) + " out of " + str(t) + " sessions failed."
    out2 = "failed %: " + str(round(f/t,2)*100) + "%"
    print(out1 + "\n" + out2)

get_session_status(y,m,d)