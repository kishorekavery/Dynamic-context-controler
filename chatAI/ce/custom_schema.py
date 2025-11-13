import pandas as pd
import os, requests
import joblib
import operator, math
from collections import Counter
from nltk import ngrams
from .ai_nlp import remove_stopwords
from .ai_textclass import sim, split_alpha_numeric


global_dict_path = os.path.dirname(os.path.abspath(__file__))+"/global_dict.pkl"
if not os.path.exists(global_dict_path):
    joblib.dump({}, global_dict_path)


def digit_filter(word):
    clist = [",", "."]
    for c in clist:
        word = word.replace(c,"")
    return word
    

def get_unique(df_series):
    ulist = [s for s in set([sym.strip() \
                for symset in df_series \
                for sym in str(symset).split('<>')])\
            if s!=""]
    return ulist


def list_to_lstring(lx, sep):
    options=""
    for opt in lx:
        options=options+opt+sep
    return options.strip(sep)


def schema_validations(last_bot_query, query, converser_name, converse_data, cc_data):
    
    sts=[]
        
    # bmi #################################################################
    if converse_data[cc_data['last_ask_param']]['expected_values']==[]:
        metric=0
        mlist = ["height", "weight"]
        for m in mlist:
            if m in last_bot_query:
                metric=1; break
    
        if metric==1:
            query = split_alpha_numeric(query).lower()
            qlist = query.split()
            
            alt_query = 0
            
            metrics = {
                    "m" : ["m","meter","meters","mtr"],
                    "i" : ["in","inch","inches"],
                    "f" : ["ft", "feet", "foot"],
                    "c" : ["cm","cms", "centimeter","centimeters"],
                    "k" : ["kg","kgs","kilo","kilogram"],
                    "lp" : ["lb","lbs","pound","pounds"]
                    } 
    
            conversion = {"m":1, "i":0.0254, "f":0.3048, "c":0.01, 
                          "k":1, "lp":0.453592}
        
            for t in range(len(qlist)):
                token = qlist[t]; #print(token)
                temp_token = digit_filter(token); # makes the float as digit
                if temp_token.isdigit():
                    flag=0
                    if t+1 < len(qlist):
                        next_token = qlist[t+1]
                        for u in metrics:
                            if next_token[0] in u:
                                if next_token in metrics[u]:
                                    token = round(float(token)*conversion[u],2)
                                    alt_query = alt_query + token; #print(alt_query)
                                    flag=1
                                    break
                    if flag == 0:
                        sts.append(-1)
                    else:
                        sts.append(1)
            
            if -1 in sts:
                alt_query = """Please resubmit values with specific unit of measurements. 
                <br>Ex: 1.6 meter , 60 kg, 5 feet ..etc."""
            
            elif alt_query == 0:
                alt_query = query
                
            return str(alt_query), sts
    # bmi #################################################################
    
    return query, sts
        


def read_transform(path):
    graph = joblib.load(global_dict_path); #print(graph)
    all_sym = []
    
    if "words" not in graph:
        graph["words"]=[]
        
    if "weights" not in graph:
        graph["weights"]={}
    
    for f in os.listdir(path):
        if f[-4:].lower()!=".csv": continue
        print("Transforming -->", f)
        
        data = pd.read_csv(path+"/"+f, encoding = "ISO-8859-1"); 
        print(data.head(1)); print("")
        
        converser_name = data["schema"][0].lower(); 
        print(converser_name); print("")
        
        known=0
        if converser_name not in graph:
            graph[converser_name] = {}
        else:
            known=1
        
        if "sym_weights" not in graph[converser_name]:
            graph[converser_name]["sym_weights"]={}
        
        for d in data['Diagnosis']:
            f = data[data['Diagnosis']==d]
            graph[converser_name][d] = []
            graph[converser_name][d] = graph[converser_name][d] + (get_unique(f['Additional Symtom']))
            graph[converser_name][d] = graph[converser_name][d] + (get_unique(f['Past Medical History']))
            graph[converser_name][d] = graph[converser_name][d] + (get_unique(f['Exposure to Medication']))
            graph[converser_name][d] = graph[converser_name][d] + (get_unique(f['Social History']))
            all_sym = all_sym + graph[converser_name][d]
            
            for item in graph[converser_name][d]:
                
                ilist = remove_stopwords(item.split())
                ibigrams = [gram[0]+" "+gram[1] for gram in ngrams(ilist, 2)]
                ilist = ilist + ibigrams
            
                for w in ilist:
                    if known==1: # avoid repeatedly adding words into graph
                        if w not in graph["words"]:
                            graph["words"].append(w)
                    else:
                        graph["words"].append(w)
                    
    for w, c in Counter(graph["words"]).items():
        graph["weights"][w.lower().strip()]=(1/c)
    
    all_sym = [s for s in set(all_sym)]
    for cname in graph:
        if cname in ["words", "weights", "sym_weights"]: continue
        sym_weight = {}
        for dx, kb in graph[cname].items():
            for sym in all_sym:
                if sym not in sym_weight:
                    sym_weight[sym] = 0
                if sym in kb:
                    sym_weight[sym] = sym_weight[sym]+1
    
        graph[cname]["sym_weights"] = sym_weight
#    for k, v in graph.items():
#        print(k, ":", v)
#        print("")
        
    joblib.dump(graph, global_dict_path)
    
    return



def scoring_dx(score_dict, kb_dict, graph, converser_name, observations):
    
    ignorex = ['nan', 'none']
    score_dict = {}
    user_critical_symps = []
    obs=[]
    
    for t in observations:
        t = t.lower().strip()
        t = t.replace(",", " ")
        t = t.replace(".", "")
        
        if t == "": continue
        if "no " in t : continue
        if "not " in t : continue
        if "none" in t: continue
        
        if "weight loss" in t:
            user_critical_symps.append("weight loss")
        s = remove_stopwords(t.split())
        obs.append(s)
        
    print("Observations====>", obs); print("")
    
#    print(graph[converser_name]["sym_weights"]); print("")
    
    
    for dx, kb in graph[converser_name].items():
        symptom_score=0; net_score=0; symptoms = []; match_dict = {}
        dx_lower = dx.lower()
        kb = [k for k in kb if k not in ignorex]
        
        if "cancer" in dx_lower:
            if "weight loss" not in user_critical_symps: 
                continue
            else:
                symptom_score = 2
        
        
#        print(kb); print("")
        for sym in kb:
            ssym = remove_stopwords(sym.lower().split())
            for usym in obs:
                for kw in usym:
                    if kw in ssym:
                        if sym not in match_dict: 
                            match_dict[sym]={}
                        if kw not in match_dict[sym]:
                            match_dict[sym][kw]=0
                        if kw in graph["weights"]:
                            match_dict[sym][kw] = graph["weights"][kw]
                    
       
#        print(match_dict); print("")
        matchlen = len(match_dict)
        if matchlen>0:
            for sym in match_dict:
                msym_len = len(match_dict[sym])
                symlist = remove_stopwords(sym.split())
                sym_word_ratio = msym_len/len(symlist); # match words / total words in symptom
                
                if sym_word_ratio > 0.5:
                    symptoms.append(sym); #print(match_dict[sym], symlist); print("")
                    if sym in graph[converser_name]["sym_weights"] and graph[converser_name]["sym_weights"][sym]>0:
                        sym_weight = (len(graph[converser_name])-1) / graph[converser_name]["sym_weights"][sym]
                        symptom_score = symptom_score + sym_weight
#                    print(dx[:20], sym, sym_weight)
                    

        if symptoms != []:
            net_score = (len(symptoms)*(symptom_score)*0.5) / len(kb)
#            print(dx[:20], symptoms, symptom_score, net_score)
            
        if net_score > 0.1: 
            score_dict[dx]=net_score
            kb_dict[dx]=symptoms
            
    return score_dict, kb_dict



def run_diagnosis(observations, converser_name):
    graph = joblib.load(global_dict_path); #print(graph)
    score_dict = {}; kb_dict = {}; dx_report={}
    
    converser_name = converser_name.lower()
    
    if converser_name in ["run_diagnosis"]:
        for converser_name in graph:
            if converser_name in ["words", "weights"]: 
                continue
            
            score_dict, kb_dict = scoring_dx(score_dict, kb_dict, graph, converser_name, observations)
        
    else:
        if converser_name not in graph:
            print("converser name not in graph")
            return "unknown", dx_report
    
        score_dict, kb_dict = scoring_dx(score_dict, kb_dict, graph, converser_name, observations)
    
    
    if len(score_dict) == 0:
        print("score is 0")
        return "unknown", dx_report
    
    rank_dict=sorted(score_dict.items(),key=operator.itemgetter(1),reverse=True)
#    print("ranks of dx------->", rank_dict)
    
    result = "...<br><br>"; limit=5; c=0; collected=[]; max_score=0; last_score=0
    for dx, score in rank_dict:
        
        if c>=limit: break
    
        idx = str(dx).lower().strip()
        if dx == "nan": continue
        if dx == "": continue
        if dx == "sym_weights": continue
        idx = idx[:20]
        idx = idx.replace(" ","")
        idx = idx.replace("\n","")
        
        if max_score == 0:
            max_score = score
#        print(idx, score, max_score)
            
        if idx not in collected:
            collected.append(idx)
            
            if score>=1: 
                score = (score/max_score)-0.05
            
            score_format = "Confidence: " + str(round(score*100,1)) + "% <br><br>"
            unique_sym = [s for s in set(kb_dict[dx])]
            symptoms_data = "Symptoms considered: " + str(unique_sym) + "<br><br>"
            dx_data = "Diagnosis: " + dx.replace("\n", "")
            
            roc = abs(last_score-score)/score; # rate of change controls relavance between ranks
            if roc > 0.05 and last_score>0:
                break
            
            else:
                result = result + score_format + symptoms_data + dx_data
                dx_report[dx_data]={"Symptoms considered":[], "Confidence Score":0}
                dx_report[dx_data]["Symptoms considered"] = unique_sym
                dx_report[dx_data]["Confidence Score"] = round(score,3)
                result = result + "<br><br>(or)<br><br>"
            
            print(c, idx, last_score, score, roc)
            c=c+1
            last_score = score
            
#    for d in result.split("<br><br>(or)<br><br>"): print(d); print(" ")
        
    return result, dx_report
    


def create_snow_incident(data):
    instance = "https://dev111532.service-now.com/"
    api_url = instance + "api/now/v2/table/incident"
    api_user="admin"
    api_password = "kniRsC15-YK$" 
    response = requests.post(api_url, json=data, auth=(api_user,api_password))
    resp=response.json(); #print(resp)
    iNo = resp['result']['number']
    iLk = api_url+'/'+resp['result']['sys_id']
    incident_link = "Incident#: " + iNo + "<br>" + "Link: " + "<a href='" + iLk + "' target='_blank'>" + iLk 
    return incident_link

# data = values  = {"short_description":"Test incident creation through REST", 
#                   "comments":"These are my comments"}
# ilink = create_snow_incident(data)
# print(ilink)


def custom_schema_check(response_code, ff_data, response_from_cc):
    if response_code == "create_incident":
        print("creating incident===>")
        api_data = ff_data["Input"]
        api_response = ""
        if len(api_data)>=2:
            try:
                api_response = create_snow_incident(api_data)
            except Exception as er:
                api_response = "Error: " + str(er)

            print("response from api------>", api_response)
            response_from_cc.append(api_response); print(response_from_cc)

    return response_from_cc
