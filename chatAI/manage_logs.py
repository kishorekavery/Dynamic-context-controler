import os
from sys_path import te_path

response={}
log_list = ["code_log", "chat_log", "search_log"]
for logdata in log_list:
    log_file = te_path+"/logs/"+logdata+".txt"
    logs = open(log_file, "r").read().split("\n")
    if len(logs) > 30:
        with open(log_file, "w") as lf:
            for line in logs[-30:]:
                lf.write(line + "\n")
    response[logdata+'_count'] = len(logs)
    response[logdata]=logs[-3:]

u=0
for fol in os.listdir(te_path+"/workspaces"):
    if os.path.isdir(te_path+"/workspaces/"+fol):
        u=u+1

response["users"]=u
response_str = ""
for k, v in response.items():
    response_str = response_str+str(k)+" : " + str(v) + "<br><br>"
    print(k, v); print("")