from .ai_textclass import word_mix, sim, list2text, split_spl_chr, ngram_compile
from .ai_nlp import remove_stopwords
import torch
from .ai_datetime import find_convert_date, check_date
from dateutil.parser import parse
import os, ast, random
from .semantics import neglist, pverbs, wh
from .cc_response import cc_response
from .common import common
from .search_docs import clean_terms
from .ai_text2num import text2num
from collections import Counter
from .use import get_embeddings, cos_matrix_multi, cos_score
import numpy as np
import requests
import json
import webbrowser
import pandas as pd
from .custom_schema import run_diagnosis, read_transform, schema_validations, digit_filter
from .schema_builder import build_schema, modify_schema, delete_schema
from .conditional_weights import get_risk_score
from datetime import datetime, timedelta
from tensorflow.python.ops.numpy_ops import np_config
np_config.enable_numpy_behavior()
from .text_preprocess import fileHandler

confidence_level=0.85
cc_template = {'stage': 0, 'data': {}, 'converser_name': '', 'last_ask_param':'', 
               'last_answered_param':'','attempt':0, 'transfer':0, 'check_point':0, 
               'attempt':0, 'converse_status':0, 'build_level':0}




def load_converse(converser_name, file_data, server_path, bot_name, userid):
    converser_name = converser_name.lower()
    # response to fail cases and revoke words are default
    cc_trg_status=[]
    memory_path = server_path+"memory/"+bot_name
    
    converse_index = memory_path+"/"+"converse_index.json"
    converse_map = json.loads(open(converse_index,"r").read())
    
    converse_path = memory_path+"/"+"converse_data"
    converse_data = converse_path+"/"+converser_name+".txt"
            
    summary_path = memory_path+"/"+"converse_summary.txt"
    converse_summary = ast.literal_eval(open(summary_path,"r").read())
    if converser_name not in converse_summary:
        converse_summary[converser_name] = {}
    
    print("load converse--->")
    param_config = json.loads(file_data) #print(param_config)

    invoke_list = [i.strip() for i in param_config['invoke_intents'].split(";") if i.strip() != ""]
    intent_type = param_config['intent_type']
    converser={}
    steps = 0

    for k, param in param_config.items():
        if k not in ["schema_name", "invoke_intents", "intent_type"]:
            param_key = param["bot_parameters"]
            converser[param_key]={}
            converser[param_key]["param_type"]=param["parameter_type"]
            converser[param_key]["bot_query"]=param["bot_query"]
            converser[param_key]["info_type"]=param["info_type"]
            converser[param_key]["expected_values"]=[i.strip() for i in param['expected_values'].split(";") if i.strip() != ""]
            converser[param_key]["check_point"]=param["check_point"]
            converser[param_key]["check_point_input"]=param["check_point_input"]
            converser[param_key]["check_point_response"]=param["check_point_response"]
            converser[param_key]["fulfilment_type"]=param["ff_endpoint"]
            converser[param_key]["fulfilment_input"]=param["ff_endpoint_input"]
            converser[param_key]["closure_msg"]=param["closure_message"]
            converser[param_key]["calculation"]=param["calculation"]
            converser[param_key]["summary_text"]=param["summary_text"]
            converser[param_key]["confirmation"]=param["confirmation_format"]
            converser[param_key]["value_to_yes"]=param["value_to_yes"]
            converser[param_key]["value_to_no"]=param["value_to_no"]
            converser[param_key]["transfer_to_yes"]=param["transfer_to_yes"]
            converser[param_key]["transfer_to_no"]=param["transfer_to_no"]
            converser[param_key]["gender"]=param["gender"]
            
        steps=steps+1

        
    # print("invoke list=====>", invoke_list)

    emblist = get_embeddings(list(invoke_list)).tolist(); #print(emblist)
    converse_map[converser_name]=(invoke_list, emblist, intent_type)
    with open(converse_index,"w") as cfile: cfile.write(json.dumps(converse_map))
    
    with open(converse_data,"w") as cd: cd.write(str(converser))
    
    # #summary initiate
    # converse_summary[converser_name]["main"] = "User approached for " + str(invoke_list[0]) + ". "
    # for param_key in converser:
    #     converse_summary[converser_name][param_key] = converser[param_key]["summary_text"]
    # with open(summary_path,"w") as cs: cs.write(str(converse_summary))
    
    cc_trg_status = "trained steps:"+str(steps)
    
    return cc_trg_status



def normalize(query):
    query_terms = split_spl_chr(query).split(); #print(query)
    for tag, itemlist in common.items():
            for item in itemlist:
                if item in query_terms: query_terms.remove(item)
    query_list = remove_stopwords(query_terms)
    query_terms = [w for w in clean_terms(query_list) if word_mix(w) not in ['s'] and len(w)>=2]
    norm_query = flatten_text(list2text(query_terms," "))
    return norm_query


def narrow_normalize(query):
    query_terms = split_spl_chr(query).split(); #print(query)
    for tag, itemlist in common.items():
            for item in itemlist:
                if item in query_terms: query_terms.remove(item)
    query_list = remove_stopwords(query_terms)
    return list2text(query_list," ")


def flatten_text(query):
    #no words to be removed
    queryx = list2text(sorted(set(query.strip().lower().split()))," ")
    return queryx


def list_strip(response):
    if response == list and len(response)>1:
        response = [resp for resp in response if resp.strip()!='']
    return response


def clean_up(cc_path):
    with open(cc_path,"w") as cfile: 
        cfile.write(str(cc_template))
    cc_data = ast.literal_eval(open(cc_path,"r").read())
    return cc_data

def clean_up_tr(cc_track):
    with open(cc_track,"w") as cfile: 
        cfile.write(str({}))
    cc_tr = ast.literal_eval(open(cc_track,"r").read())
    return cc_tr

def check_structure(cc_data):
    for k in cc_template:
        if k not in cc_data:
            cc_data[k]=cc_template[k]
    return cc_data
    

def write_up(cc_path, cc_data):
     with open(cc_path,"w") as cfile: 
         cfile.write(str(cc_data))

    
def negative_sensing(query):
    #handling negative requests
#    print(query, neglist)
    negative=0
    # for neg in neglist:
    #     if neg in query: negative=1; break
    # if 'not' in query.split(): negative=1
    return negative
    

def check_response_fail(query, param, converse_data):
    check_fail = []
    if negative_sensing(query)==1:
        val_resp = random.choice(cc_response["response_fail"])
        val_resp = val_resp.replace("<parameter>","Your response")
        check_fail = [val_resp]
    return check_fail



def generate_combinations(s, n):
    ngram_list=[]
    slist = s.split(); b=1; covered_p=0; p=0
    if n==1: return slist
    tlist=[]
    for r in range(n):
        tlist = tlist+slist
    while p <len(tlist):
        w = tlist[p]
        for i in range(b, n):
            covered_p = covered_p + i
            if covered_p>=len(tlist): break
            w = w+' '+tlist[covered_p]
        if len(w.split())==n and w not in ngram_list:
            ngram_list.append(w)
            
#        print(p, w, covered_p, len(tlist)-1)
        if covered_p>=len(tlist): 
            p=p+1 ; #print(p)
            covered_p = p
            if p == len(tlist)-1: break
    #print(ngram_list)
    return ngram_list


def iterate_sim(expected, response):
    cur_sim=0; match=0
    exp_list = expected.split()
    if len(exp_list)==0: return cur_sim
    res_list = response.split()
    for res in res_list:
        if res in exp_list:
            match=match+1
        else:
            for exp in exp_list:
                if sim(exp,res)>confidence_level:
                    match=match+1; break
    #print(expected, response, match)
    cur_sim = match/len(exp_list); 
    return cur_sim
    

def consolidate_params(converse_data, cc_data):
    for param in converse_data:
        check_input = converse_data[param]['check_point_input'].split(';')
        check_input = list_strip(check_input)
        if len(check_input)>0 and param in cc_data['data'] \
        and cc_data['data'][param]!=[]:
            #print('in consolidate>>>>', param, "//", check_input)
            for paramc in cc_data['data']:
                if paramc != param: continue
                if paramc not in converse_data: continue
                check_found=converse_data[paramc]['check_point_input'].split(';')
                check_found = list_strip(check_found)
                found=0
                for attrib in check_found:
                    if attrib in check_input: found=1; break
                if found == 1 and cc_data['data'][paramc]==[] and \
                    cc_data['last_ask_param'] != paramc:
                        print('consolidate_param', paramc)
                        cc_data['data'][paramc]=['skipped']
    return cc_data
        

def match_counts(cc_data,converse_data=False,param=False):
    counter=0
    for k in cc_data['data']:
        if cc_data['data'][k]!=[]: counter=counter+1
    print("collection match", len(cc_data['data']),"==", counter,'-->',cc_data)#,'--->',converse_data[param])
    if param!=[]:   
        print(param)
        if param!=[] and cc_data['stage'] in [2,3,4]:
            counter=counter-1;print('inside counter--->')
    if len(cc_data['data']) == counter:
        cc_data['converse_status'] = 1; print("cc4")
    return cc_data



def cc_closure(cc_data, cc_path, converse_data, param, ff_data_path, summary_data):
    response = []; session_stage=0; dx_report={}
    print("In closure===>", param)
    
    if param=="predict_dx":
        observations = summary_data.split("; ")[1:]
        dx, dx_report = run_diagnosis(observations, cc_data['converser_name'])
#        print(observations); print(dx); 
#        print(converse_data[param]['closure_msg']); print("")
        if summary_data!="" and dx!="":
            converse_data[param]['closure_msg'] = converse_data[param]['closure_msg'].replace("<dx>", dx)
            print(converse_data[param]['closure_msg']); print("")
        else:
            converse_data[param]['closure_msg'] = \
            """I don't have exact idea to analyze these symptoms.
            Please consult with our doctors.
            """
            
            
    if param.strip()=="":
        print("cc0")
        response = [random.choice(cc_response['bot parameter empty error'])]
    else:
        if converse_data[param]['closure_msg'].strip()!='':
            print("cc1")
            closure_msg = converse_data[param]['closure_msg']                    
            closure_msg = replace_parameters(cc_data, closure_msg)
            if closure_msg != "":
                cc_data['converse_status'] = 1
            response = [closure_msg]
            cc_data['data'][param].append("c")
        
        if cc_data['transfer']==1:
            print("cc2")
            for parameters in converse_data:
                if parameters in cc_data['data'] and cc_data['data'][parameters]==[]:
                    cc_data['data'][parameters]==['transfered']; print("cc2.1"); break
        
                       
        cc_data = consolidate_params(converse_data, cc_data)
        if cc_data['converse_status'] != 1:
            cc_data = match_counts(cc_data,converse_data,param)
    
        cc_data['stage']=0
        _ = clean_up(cc_path)
        cc_data['stage']==4
        session_stage=1
        cc_data['attempt']=0
        
    print("Out closure===>", response)
    return cc_data, response, session_stage, dx_report




def evoluate_converse(converse_data, cc_data, param, query, tag_mix):
    response=[]; found=0; options=[]; risk=0; risk_th=0
    cc_data['data'][param]=list_strip(cc_data['data'][param])
    print("query in evoluate converse--->", query)
    narrow_query = narrow_normalize(query)
    query_tokens=query.split()
    
    if converse_data[param]['param_type'].lower() in ['text','multi_choice', 'single_choice']:
        print(2.0)
        
        if converse_data[param]['info_type'].lower()=='option_list':
            print(2.1)
            
            exw=0
            for expected in converse_data[param]['expected_values']:
                if expected.strip() == '': continue
                
                if "=" in expected:
                    print("expected------>", expected)
                    exr = expected.split("=")[0].lower().strip()
                    exw = float(expected.split("=")[1].strip())
                else:
                    exr = expected.lower().strip()
                    
                if converse_data[param]['param_type'].lower() in ['multi_choice']:
                    print(2.2)
                    print("In evoluate converse multi choice===>",exr," vs ", query)
                    
                    query_split = [q.strip() for q in query.split(";") if q.strip()!='']
                    
                    for queryx in query_split:
                        qur = queryx.lower().strip()
                        if exr.replace(" ","") == qur.replace(" ",""):
                            print(2.21)
                            cc_data['data'][param].append(exr); #print(cc_data['data'])
                            found=1
                            if exw >= risk_th: risk=exw
                else:
                    print(2.3)
                    print("In evoluate converse single choice===>",exr," vs ", query)
                    qur = query.lower().strip()
                    if exr.replace(" ","") == qur.replace(" ",""):
                        print(2.31)
                        cc_data['data'][param].append(exr)
                        found=1
                        if exw >= risk_th: risk=exw
                    
                if found == 1:
                    print(2.4)
                    cc_data['last_ask_param']=''
                    cc_data['last_answered_param']=param
                    cc_data['stage']=0
                    break
                

            if cc_data['data'][param]==[] and cc_data['last_ask_param']==param and cc_data['stage'] != 'correction_stage':
                print(2.5)
                exp_values = converse_data[param]['expected_values']
                if "=" in exp_values[0]:
                    options = [pair.split("=")[0].strip() for pair in exp_values]
                else:
                    options = exp_values
                response.append(random.choice(cc_response["options"]) + "... If not, you can 'cancel' for new conversation or 'startover' this conversation")
                cc_data['stage']='q'
                
                
        else:
            print(2.5)
            if query.strip() != "":
                cc_data['data'][param].append(query.strip())
                cc_data['last_ask_param']=''
                cc_data['last_answered_param']=param
                cc_data['stage']=0
                    
    #---------------------------------------------------------------------------------#
    
    if converse_data[param]['param_type'].lower()=='number':  #spacy
        print(3.1)
        for w in query.split():
            wn = digit_filter(w); #alternate value for numerical word to check
            if word_mix(wn)=='n':
                print(3.2)
                cc_data['data'][param].append(w)
                cc_data['last_ask_param']=''
                cc_data['last_answered_param']=param
                found=1
                cc_data['stage']=0
                break
        
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(3.3)
            response.append(random.choice(cc_response["not_a_number"]))
            cc_data['stage']='q'    
    
    #---------------------------------------------------------------------------------#
    
    if converse_data[param]['param_type'].lower()=='date':#[{"ENT_TYPE": "DATE"}]
        print(4.1)
        dt = find_convert_date(query); print(dt)
        dtlist=[str(d).strip() for d in dt if str(d).strip()!='']
        
        if len(dtlist)==3:
            print(4.2)
            dt = str(dtlist[0])+'/'+str(dtlist[1])+'/'+str(dtlist[2])
            try:
                asd=parse(dt)
                cc_data['data'][param].append(dt)
                cc_data['last_ask_param']=''
                cc_data['last_answered_param']=param
                found=1
                cc_data['stage']=0
            except:
                print(4.3)
                response.append(random.choice(cc_response["not_a_date"]))
                cc_data['stage']='q' 
        
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(4.3)
            response.append(random.choice(cc_response["not_a_date"]))
            cc_data['stage']='q'    
    
    #---------------------------------------------------------------------------------#
    
    if converse_data[param]['param_type'].lower()=='path':
        print(5.1)
        fpath = narrow_query.strip()
        if '/' in fpath or '\\' in fpath:
            print(5.2)
            cc_data['data'][param].append(fpath)
            cc_data['last_ask_param']=''
            cc_data['last_answered_param']=param
            found=1
            cc_data['stage']=0
        
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(5.3)
            response.append(random.choice(cc_response["not_a_path"]))
            cc_data['stage']='q'
    
    #---------------------------------------------------------------------------------#
            
    if converse_data[param]['param_type'].lower()=='id':
        print(6.1)
        rules={'format':[], 'len':[], 'tokens':[]}
        if converse_data[param]['expected_values']!=[]:
            print(6.21)
            for val in converse_data[param]['expected_values']:
                rules['format'].append(word_mix(val))
                rules['len'].append(len(val))
                rules['tokens'].append(len(val.split()))
        else:
            #default id configurations
            print(6.22)
            rules['format'] = ['n','an','ans']
            rules['len'] = [1,20]
            rules['tokens'] = [1]
            
        print("rules===>",rules)
        ngram_list = ngram_compile(query,max(rules['tokens']))
        print("ngrams===>",ngram_list)
        myval=""
        for ngram in ngram_list:
            match=0  
            if word_mix(ngram) in rules['format']: #orth 
                match=match+1; #print(word_mix(ngram))
            if len(ngram) in rules['len'] or \
            (len(ngram)>=min(rules['len']) and len(ngram)<= max(rules['len'])): 
                match=match+1; #print(len(ngram))
            if len(ngram.split()) in rules['tokens']: 
                match=match+1; #print(len(ngram.split()))
            if match==3: myval=ngram; break
        
        if myval.strip()!="":
            print(6.3)
            cc_data['data'][param].append(myval)
            cc_data['last_ask_param']=''
            cc_data['last_answered_param']=param
            found=1
            cc_data['stage']=0
                
            
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(6.4)
            resp_val=random.choice(cc_response["not_a_id"])
            resp_val=resp_val.replace(" <param>"," "+str(param))
            response.append(resp_val)
            cc_data['stage']='q'
                
    #---------------------------------------------------------------------------------#
                
    if converse_data[param]['param_type'].lower()=='yes_or_no':
        if 'accept' in tag_mix and 'reject' not in tag_mix:
            print(7.1)
            if converse_data[param]['value_to_yes'].strip() != "":
                cc_data['data'][param] = [converse_data[param]['value_to_yes']]
            else:
                cc_data['data'][param].append('yes')
            cc_data['last_ask_param']=''
            cc_data['last_answered_param']=param
            cc_data['stage']=0
            found=2
        elif 'reject' in tag_mix:
            print(7.2)
            if converse_data[param]['value_to_no'].strip() != "":
                cc_data['data'][param] = [converse_data[param]['value_to_no']]
            else:
                cc_data['data'][param].append('no')
            cc_data['last_ask_param']=''
            cc_data['last_answered_param']=param
            cc_data['stage']=0
            found=2
        else:
            print(7.3)
            options = ["Yes", "No"]
            response.append(random.choice(cc_response["options"]))
            cc_data['stage']='q'
         
            
    #---------------------------------------------------------------------------------#
    
    if converse_data[param]['param_type'].lower()=='mm-yyyy':
        print(8.1)
        dt = find_convert_date(query); print("dt-->",dt)
        dtlist=[str(d).strip() for d in dt if str(d).strip()!='']; print("dtlist==>",dtlist)
        if len(dtlist)==2 and len(dtlist[1])==4:
            print(8.2)
            dt = str(dtlist[0])+'-'+str(dtlist[1])
            cc_data['data'][param].append(dt)
            cc_data['last_ask_param']=''
            cc_data['last_answered_param']=param
            found=1
            cc_data['stage']=0
        
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(8.3)
            response.append(random.choice(cc_response["not_a_date"]))
            cc_data['stage']='q'    
            
        
    #---------------------------------------------------------------------------------#
    
    if converse_data[param]['param_type'].lower()=='email_id': #spacy
        print(9.1)
        for word in query_tokens:
            if word.like_email:
                print(9.2)
                cc_data['data'][param].append(word.text)
                cc_data['last_ask_param']=''
                cc_data['last_answered_param']=param
                found=1
                cc_data['stage']=0
        
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(9.3)
            response.append(random.choice(cc_response["not_a_emailid"]))
            cc_data['stage']='q'
        
    #---------------------------------------------------------------------------------#
    
    if converse_data[param]['param_type'].lower()=='mobile_no': #spacy
        print(10.1)
        for word in query_tokens:
            if word.is_digit and len(word)>=10:
                print(10.2)
                cc_data['data'][param].append(word.text)
                cc_data['last_ask_param']=''
                cc_data['last_answered_param']=param
                found=1
                cc_data['stage']=0
        
        if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
            print(9.3)
            response.append(random.choice(cc_response["not_a_mobileno"]))
            cc_data['stage']='q'
    
    response = list_strip(response)
    return cc_data, response, found, options, risk            



def calculate_converse(cc_data, converse_data, param):
    calc = converse_data[param]['calculation'].strip()
    result = ""; status = 0
    if calc!='':
        for p in cc_data['data']:
            if cc_data['data'][p]==[]: continue
            if converse_data[p]['param_type']=='mm-yyyy':
                if '<yyyy>' in calc: 
                    calc=calc.replace('<yyyy>',cc_data['data'][p][0].split('-')[1])
                if '<mm>' in calc: 
                    calc=calc.replace('<mm>',cc_data['data'][p][0].split('-')[0])
            else:
                if '<'+p+'>' in calc: 
                    calc=calc.replace('<'+p+'>', str(cc_data['data'][p][0]))
        try:
            result = eval(calc.replace("'",""))
            if type(result) == datetime:
                result = result.strftime("%d-%b-%Y")
            status = 1
        except:
            result = ""
            status = 0
    
    if status == 1:
        if type(result) != str:
            result = round(result,2)
        cc_data['data'][param]=[result]
        
    return result, status, cc_data



def transfer_intent(param, converse_data, response_key, converse_map):
    transfer_converse=""; print("param in transfer intent--->", param)
    transfer=''		   
    transfer_to = converse_data[param]['transfer_to_'+str(response_key)].strip().lower()
    print("transfer to >>>>>>>>>>>>", transfer_to)
    if transfer_to!='':
        print("key-->",'transfer_to_'+str(response_key))
        if transfer_to == "end_converse":
            print("transfer_to in loop==>", "end_converse")
            transfer_converse = "end_converse"
        elif transfer_to == "continue":
            print("transfer_to in loop==>", "continue")
            transfer_converse = "continue"
        else:
            for index_name, invoke_list in converse_map.items():
                if index_name.strip().lower() == transfer_to:
                    print("transfer_to in loop==>", index_name)
                    transfer_converse = transfer_to
                    transfer='external'
                    break
    if transfer_to!='' and transfer_converse=="":
        for each_param in converse_data:
            if each_param.strip().lower() == transfer_to:
                print("transfer_to in internal_loop==>", each_param)
                transfer_converse = transfer_to
                transfer='internal'
                break
    return transfer_converse,transfer			 

  
# in progress code ------------------------------------------------------------
def execute_fulfillment(api,ff_data,cc_data, cc_path):
    ff_api_input = str(ff_data['Input']).strip().split(';')
    idict = ast.literal_eval(str(ff_api_input))
    url = api.strip();
    #--------------------------------------------------
    try:
        ff_response = requests.post(url, json=eval(str(idict[0]))).text;return json.loads(ff_response)["output"]
    except:
        ff_response = '0';return ff_response
    #--------------------------------------------------
    
    
    
def replace_parameters(cc_data, collected):
    for p, v in cc_data['data'].items():
        param_format = "<"+str(p)+">"
        #print('0-0-0',param_format,'0-0-0',collected)
        f=collected.lower().find(param_format)
        if f>=0:
            found=collected[f:f+len(param_format)]
            collected = collected.replace(found, "'"+list2text(v," ")+"'")
    return collected


def replace_terms(query):
    query = query.lower()+" "
    replist={"modify":["edit", "write"], 
             "it":["this","that"],
             "incident":["ticket"],
             "don't know":["no clue", "no idea"],
             "connect":["talk","speak"],
             "human agent":["live agent","support agent", "support executive", "real person", "live person"],
             "issue":["problem","toruble","unable","cant","can't","need help", "help me"]
             }
    for k,v in replist.items():
        for w in v:
            w=w.lower()+" "
            if w in query:
                query = query.replace(w, k+" ")
                break
    return query


#-----------------------------------------------------------------------------------

def check_point_eval(converse_data, param, cc_data, cp_exp_resp, cp_usr_resp):
    proceed=0
    m=0;
    ptype=0
    if param[-4:] == "_not": ptype=1
        
    for c in range(len(cp_usr_resp)):
        if len(cp_exp_resp)==0: break
        # cp_exp_resp = checkpoint input in schema
        paramx=cp_usr_resp[c]
        exp=cp_exp_resp[c]
        multi_exp = [e.strip() for e in exp.split("+")]
        
        if paramx in cc_data['data'] and cc_data['data'][paramx]!=[]:
            print(1.111)
            print("param_as_input==>", paramx)
            user_response=""
            for vl in cc_data['data'][paramx]:
                if vl not in ['p','f']:
                    user_response = str(vl).strip().lower()
            print("user_response vs cp_exp_resp===>", user_response, "vs", cp_exp_resp)
            
            
            if param[-4:] == "_not":
                print("_not parameter XXXXXXXXXXXXXXXXXX ", param)
                if user_response not in cp_exp_resp:
                    m = len(cp_exp_resp); break
                else:
                    m = 0; break
                
            if "+" in exp:
                print("Multiple expectations --->", multi_exp)
                if (ptype == 0 and user_response in multi_exp) \
                or (ptype == 1 and user_response not in multi_exp):
                    print(1.112)
                    m=m+1
                    cc_data['check_point']=1
                    break
                elif (ptype == 1 and user_response in multi_exp):
                    m = 0; break
                        
            else:
                print("Single expectations --->", cp_exp_resp)
                if (ptype == 0 and user_response in cp_exp_resp) \
                or (ptype == 1 and user_response not in cp_exp_resp):
                    print(1.112)
                    m=m+1
                    cc_data['check_point']=1
                    break
                elif (ptype == 1 and user_response in cp_exp_resp):
                    m = 0; break
                        
    #user inputs are matching more than 50% of checkpoints
    print("Checkpoint matches--->", m, " / ", len(cp_usr_resp))
    
    #customizations for 911 CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC
    if '911' in param:
        if m >= len(cp_usr_resp)*0.4: 
            proceed = 2
    else:
        if m >= len(cp_usr_resp)*1.0:
            proceed = 2

    return proceed


######################################################################################
    

def range_validations(validation, result):
    
    proceed=0
    
    if '<=' in validation:
        value = float(validation.replace('<=','').strip())
        if result<=value:
            print("result level----> ", result,"<=",value)
            proceed=2
    
    elif '<' in validation:
        value = float(validation.replace('<','').strip())
        if result<=value:
            print("result level----> ", result,"<",value)
            proceed=2
            
    elif 'to' in validation:
        values = validation.split('to')
        val1 = float(values[0].strip())
        val2 = float(values[1].strip())
        if result>val1 and result<=val2:
            print("result level----> ", result,": ", val1, "to",val2)
            proceed=2

    elif '>' in validation:
        value = float(validation.replace('>','').strip())
        if result>value:
            print("result level----> ", result,">",value)
            proceed=2
            
    elif '>=' in validation:
        value = float(validation.replace('>=','').strip())
        if result>value:
            print("result level----> ", result,">=",value)
            proceed=2

    return proceed



######################################################################################

def read_converse(query, search_norm, server_path, bot_name, userid, sessionid, gender, ai_response, tag_mix, converser_name):
    response_code = 0
    correction_made=0
    risk=0
    command = query.strip().lower()
    command = command.replace(" ","")
    cquery=""
    print("command ===> ", command)
    
    tdy = datetime.today()
    mdy = str(tdy.month)+"-"+str(tdy.day)+"-"+str(tdy.year)
    hms = ":"+str(tdy.hour)+":"+str(tdy.minute)+":"+str(tdy.second)
    curtime = mdy+hms
    
    print("");print("tagmix========================>", tag_mix);
    org_query = query
    #query = text2num(query).lower().strip()
    print(""); print("query---> ",query); print("search norm---> ", search_norm)
    
    ff_template={"Type":'', "Auth":'', "Input":'', "Api":'', "Output":'', "R_Code":''}
    response=[]; options=[]; session_stage=0; dx_report={}

    memory_path = server_path+"memory/"+bot_name
    session_path = memory_path+"/sessions/"+sessionid
    user_path = memory_path+"/users/"+userid
    try:
        schedule_list = open(server_path+"config/"+"schedules.txt","r").read().split("\n"); print(schedule_list)
    except:
        schedule_list = []
    schedule_path = user_path+"/"+"schedule_data.txt"
    converse_index = memory_path+"/"+"converse_index.json"
    cc_path = session_path+"/"+"cc.txt"
    last_converse = session_path+"/"+"last_converse.txt"
    ff_data_path = session_path+"/"+"ff_data.txt"
    cc_tracker=session_path+"/"+"cc_flow.txt"
    last_options_path = session_path+"/"+"last_options.txt"
    session_data_path = session_path+"/"+"session_data.txt"
    session_summary = session_path+"/"+"session_summary.txt"
    summary_path = memory_path+"/"+"converse_summary.txt"

    if not os.path.exists(schedule_path):
        with open(schedule_path,"w") as sfile: 
            sfile.write(str({}))
    
    if not os.path.exists(ff_data_path):
        print("writing fullfillment data")
        with open(ff_data_path,"w") as ffile: 
            ffile.write(str(ff_template))  
            
    if not os.path.exists(cc_path):
        print("clean-up due to path not exist")
        cc_data = clean_up(cc_path)
        
    if not os.path.exists(last_converse):
        with open(last_converse,"w") as ofile: 
            ofile.write(str({}))
        
    if not os.path.exists(cc_tracker):
        print("clean-up due to path not exist")
        cc_session_data = clean_up_tr(cc_tracker)
        
    if not os.path.exists(last_options_path):
        with open(last_options_path,"w") as ofile: 
            ofile.write(str([]))
    
    if not os.path.exists(session_summary):
        with open(session_summary,"w") as sfile: 
            sfile.write(str([]))
    
    summary_data = open(session_summary).read()
    
    if not os.path.exists(converse_index):
        response = ["Index not found !"]
    else:
        converse_map = json.loads(fileHandler(converse_index,"r").read())
    

    if not os.path.exists(summary_path):
        response = ["Summary not found !"]
    else:
        converse_summary = ast.literal_eval(open(summary_path,"r").read())
    
    print("----------cleared--->")
    cc_data = ast.literal_eval(open(cc_path,"r").read())

   
    if command == 'edit' and userid == "edit_user":
        print("cc_data loaded from last converse")
        cc_data = ast.literal_eval(open(last_converse,"r").read())
        converse_map = json.loads(open(converse_index,"r").read())
        query = converse_map[cc_data['converser_name']][0][0]
        search_norm = query; print("invoke intent to query --> ", query)
   
            
    if converser_name == "":
        converser_name = cc_data['converser_name'].strip()
            
    schedule_data = ast.literal_eval(open(schedule_path,"r", encoding="utf-8").read())
    ff_data = ast.literal_eval(open(ff_data_path,"r").read())
    cc_session_data= ast.literal_eval(open(cc_tracker,"r").read())  
    cc_data = check_structure(cc_data)
    cc_data_for_summary = cc_data 
    last_optionx = ast.literal_eval(open(last_options_path,"r").read())
    last_options = [t.strip().lower() for t in last_optionx]
    session_data = ast.literal_eval(open(session_data_path,"r").read())
    
    last_query = ""
    if len(session_data["queries"])>0:
        last_query = session_data["queries"][-1].strip().strip(";").strip()
    print("Last Query ----->", last_query)
    
    cc_data['risk_score']=0
    
    # delete_path = memory_path+"/"+"delete_data.txt"
    # delete_data = ast.literal_eval(open(delete_path,"r").read())
    # if command == "deleteschema" or delete_data['delete_level']==1:
    #     response, cc_data, options = delete_schema(query, cc_data, memory_path)
    #     return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk

    
    # with normalized, text will go thru flatten_text
    queryx = query.strip().strip(";").strip().lower()
    
    
    # Check for cancel intent----------------------------------------------------
    query_is_option = 0; print (queryx, last_options)
    for q in queryx.split(";"):
        if q.strip() in last_options:
            query_is_option = 1; break
    
    print("query_is_option check ----->", query_is_option)
    if query_is_option == 0:
    
        cancel_intents = ['cancel', 'reset', ' exit', ' abort', ' bye', ' cancel this', 
                          ' please cancel', ' please cancel this request', 
                          ' cancel request', "i don't want to proceed"]
        
        for intent in cancel_intents:
            intent = intent.strip().lower()
            isim = iterate_sim(intent, queryx)
            if isim >= 0.9:
                print("exit===>")
                response = [random.choice(cc_response["exit"])]
                response_code = 0
                options = []
                cc_data = clean_up(cc_path)
                cc_data['attempt']=0; 
                write_up(cc_path, cc_data)
                ff_data = {}
                summary_data=""
                
                try:
                    os.remove(memory_path+"/"+"build_data.txt")
                except:
                    pass
                    
                try:
                    os.remove(memory_path+"/"+"modify_data.txt")
                except:
                    pass
                    
                return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
    
    #-----------------------------------------------------------------------------
    
 

    print("intiate===>", tag_mix, " / ", converser_name, "/", cc_data)
    if cc_data['converser_name'].strip()!="":
        last_converser_name = cc_data['converser_name'].strip()
    else:
        last_converser_name = converser_name
        
    listen_stages = [0,1,'q']
    validate_stages = [2,3,4]
    
    #---------------------------------------------------------------------------------#
    
    vector = np.array(get_embeddings([query]))
    alt_sim=0; alt_sim_data=[0]; last_sim=0
    temp_converse=""; sug_converse=""; sug_options=[]
    
    if search_norm != "" and query_is_option == 0 and cc_data['transfer'] == 0 and converser_name == "":
        for index_name, invoke_pair in converse_map.items():
            
#            if invoke_pair[2].strip().lower()!="primary": 
#                continue
            if index_name in schedule_data: continue
        
            print("");print(index_name);print("-----------------------------")
            print(invoke_pair[0])
            matrix=[]
            for i in range(len(invoke_pair[0])):
                matrix.append(invoke_pair[1][i])
                txtx = invoke_pair[0][i].strip().lower()
                if txtx.strip()=="": continue
                ssim  = iterate_sim(txtx, search_norm); #print(txtx, ssim)
                qsim = iterate_sim(txtx, queryx); #print(txtx, qsim)
#                len_sn = len(search_norm)
#                len_q = len(queryx.split())
#                ssim = (len_sn*ssim)/(len_sn+1)
#                qsim = (len_q*ssim)/(len_q+1)
                alt_sim_data.append(max(ssim,qsim))
                
            vec_sim_data = cos_matrix_multi(np.array(matrix), vector.T); 
            # vec_sim_data = cos_score(matrix, vector)
            vec_sim = max(vec_sim_data) 
            alt_sim=max(alt_sim_data)
            print(alt_sim, ">", confidence_level)
            
            if vec_sim>last_sim or alt_sim>last_sim:
                last_sim=max(vec_sim, alt_sim)
                print("condition1------->")
                if alt_sim > 0.5:
                    sug_converse = index_name
                    sug_options.append(invoke_pair[0][0])
                    print("condition2------->")
                if (vec_sim>=confidence_level and alt_sim>=confidence_level/2) \
                or (alt_sim>=confidence_level):
                    temp_converse = index_name; 
                    print("Similiarity found in intent-->", temp_converse)
                    if last_sim < confidence_level: temp_converse=""
        
        if temp_converse!="":
            summary_data=""
            print('2 clean-up due to new converse')
            cc_data = clean_up(cc_path)
            cc_data['converse_status']="New"; #histroy will be cleaned-up in chat
            converser_name=temp_converse
            cc_data['converser_name']=converser_name
            cc_data['stage']=1
            
        elif sug_converse != "":
                pre = "I couldn't find exact information. <br>" +\
                "Check my suggestions are helpful and click on it."
                response = [pre]
                options = [s for s in set(sug_options)]
                cc_data['control_id']="s"
                cc_data['stage']=0
                write_up(cc_path, cc_data)
                return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
            
    
    #---------------------------------------------------------------------------------#
    
    
    if converser_name=="": 
        converser_name = cc_data['converser_name']
  
    converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
    if os.path.exists(converse_path):
        converse_data = ast.literal_eval(open(converse_path,"r").read())
        cc_data['converser_name'] = converser_name
        write_up(cc_path, cc_data)
        print("converse name exists")
    else:
        cc_data = clean_up(cc_path)
        write_up(cc_path, cc_data)
        converser_name = ""
    cc_data['converse_status']=0
   
    #CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC
        
    if sim(command, "correction")>=0.9 or (command == 'edit' and userid == "edit_user"):
        print("in correction @ 1163")
        cc_data['stage'] = 'correction_stage'
        write_up(cc_path, cc_data)
        
        steps=[]
        for param_k, user_v in cc_data['data'].items():
            if user_v != []:
                bq = converse_data[param_k]["bot_query"].strip()
                if bq != "":
                    steps.append(bq)
        if steps!=[]:
            options = steps
            response = ["Please select the conversation step to modify your response."]
            cc_data['control_id']="s"
        else:
            response = ["I don't have any inputs to modify in this session."]
        return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
    
    
    if cc_data['stage'] == 'correction_stage':
            print("correction_stage @ 1179", org_query)
            if cc_data['last_ask_param']!='':
                del cc_data['data'][cc_data['last_ask_param']]
            correction_params = []
            for param_k in converse_data:
                step = converse_data[param_k]["bot_query"]
                step_query = step.replace("<br>","")
                step_query = step_query.replace("\n","")
                step_query = step_query.replace(" ","").lower().strip()
                org_query = org_query.replace("\n","")
                org_query = org_query.replace(" ","").lower().strip()
                #print("step============>", step_query, org_query)
                if step_query == org_query:
                    correction_made=1; print("param removed @ 1186")
                    correction_params.append(param_k.lower())
                    cc_data['data'][param_k]=[]
                    cc_data['last_ask_param']=''
                    cc_data['last_answered_param']=''
                    print("param removed>>>>>", cc_data)
                    cc_data['stage'] = 0
                    write_up(cc_path, cc_data)
                    summary_data=""
                
                # check and empty any parameter configured with checkpoints
                checkp = [ei for ei in str(converse_data[param_k]['check_point_input']).strip().lower().split(';') if ei.strip()!='']
                checkcalc = converse_data[param_k]['calculation'].lower()
                print(param_k, " -- ", correction_params, " in ", checkp)
                print(param_k, " -- ", correction_params, " in ", checkcalc)
                for cp in correction_params:
                    if cp in checkp: 
                        print("checkpoint found @ 1201")
                        cc_data['data'][param_k]=[]
                        cc_data['last_ask_param']=''
                        cc_data['last_answered_param']=''
                        print("checkpoint removed>>>>>", cc_data)
                        cc_data['stage'] = 0
                        write_up(cc_path, cc_data)
                        summary_data=""
                    
                    if cp in checkcalc:
                        print("checkpoint found @ 1211")
                        cc_data['data'][param_k]=[]
                        cc_data['last_ask_param']=''
                        cc_data['last_answered_param']=''
                        print("calculation removed>>>>>", cc_data)
                        cc_data['stage'] = 0
                        write_up(cc_path, cc_data)
                        summary_data=""
                        
    #CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC
    
    
    
    transfer_converse=0; place_holder=0; found=0
    check_fail=[]; response=[]; last_param='';  option_weight=0
    
    if converser_name!="":
        print("converse===>",converser_name)
        # if converser_name in schedule_list:
        #     if converser_name not in schedule_data:
        #         schedule_data[converser_name] = {}
        #     schedule_data[converser_name]["date"] = tdy.strftime("%m/%d/%Y")
        
        ##### start over #######################################
        
        if command == "startover" and converser_name!="":
            print("In command |", converser_name)
            converse_index = memory_path+"/"+"converse_index.json"
            if os.path.exists(converse_index):
                converse_map = json.loads(open(converse_index,"r").read())
                query = converse_map[converser_name][0][0]
                print("startover query ========> ", query)
                cquery = "Ok, Let's start over again. "
                cc_data = clean_up(cc_path)
                cc_data['converser_name'] = converser_name
                write_up(cc_path, cc_data)
            else:
                response = ["Schema not found in index."]
        #########################################################
        
        ff_data['R_Code']=converser_name
        converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
        converse_data = ast.literal_eval(open(converse_path,"r").read())
        
        #schema validations
        if cc_data['last_ask_param'] in converse_data:
            last_bot_query = converse_data[cc_data['last_ask_param']]['bot_query']; print("last_bot_query---->", last_bot_query)
            query, schema_sts = schema_validations(last_bot_query, query, converser_name, converse_data, cc_data)
            print("schema validations---->", query, schema_sts)
            if -1 in schema_sts:
                response = [query]
                return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
        
        
        
        #---------------------------------------------------------------------------------#
        collected_response = []
        for param in converse_data:
            print("")
            print("-------------------")
            print("")
            print("in loop ==> ", param)
            options = []
            last_param = param
            loop_sts=0; # 0 = break at the end of step; 1 = continue to next step
            if cc_data['stage'] not in listen_stages: 
                print("not in listen stages -- ", cc_data['stage'])
                break
            
            if converse_data[param]['gender'].strip().lower() not in ["", "both"] \
            and gender.strip().lower() not in ["","both"]:
                if converse_data[param]['gender'].strip().lower() != gender:
                    continue
            
            if cc_data["last_ask_param"].strip() == param.strip():
                print("last asked repeat ====>", param, "====>", cc_data)
            
            cc_data['control_id']=""
            if converse_data[param]['param_type'].strip().lower()=="multi_choice":
                cc_data['control_id']="m"
            if converse_data[param]['param_type'].strip().lower() in ["single_choice", "yes_or_no"]:
                cc_data['control_id']="s"
        
            if param not in cc_session_data:
                cc_session_data[param]=[query,cc_data]
                write_up(cc_tracker, cc_session_data)
                
            proceed=1; check=0; found=0
            transfer_converse=0; place_holder=0; 
            check_fail=[]; response=[]
            
            # check if param not in cc data include it
            if param not in cc_data['data']:
                cc_data['data'][param]=[]
        
            cc_data['data'][param]=list_strip(cc_data['data'][param])
            if cc_data['data'][param] not in [[],['p']]: print(0.0); continue
        
            # check param has been already asked and still empty
            if cc_data['data'][param]==[] and cc_data['last_ask_param']==param:
                print(0.1, "attempts", cc_data['attempt'])
                cc_data['attempt']=cc_data['attempt']+1
                
            #corrections
            if converse_data[param]['expected_values']!=[]:
                if converse_data[param]['expected_values'][0].strip()=='':
                    converse_data[param]['expected_values']=[]
             
            print("param ==>", param, " = ", cc_data['data'][param]==[])
            #if param value is empty
            if cc_data['data'][param]==[]:
                print(1.0)
                
                check_point_type = converse_data[param]['check_point'].strip().lower()
                print("check_point_type = ", check_point_type)
                
                if check_point_type != "":
                    
                    cp_exp_resp = [es.strip().lower() for es in str(converse_data[param]['check_point_response']).split(';') if es.strip()!='']
                    print("cp_exp_resp @ ", param, "======>", cp_exp_resp)
                    
                    cp_usr_resp = [ei.strip().lower() for ei in str(converse_data[param]['check_point_input']).split(';') if ei.strip()!='']
                    print("cp_usr_resp @ ", param, "======>", cp_usr_resp)
                    
                    
                    #validations---------------------------------------------------------------------------------#
                    
                    ### checkpoint ---> parameter
                    if check_point_type=="parameter":
                        print(1.11)
                        proceed=0; check=1
                        proceed = check_point_eval(converse_data, param, cc_data, cp_exp_resp, cp_usr_resp)
                                
                    
                    ### checkpoint ---> scoring
                    if check_point_type=="risk_score":
                        print(1.12)
                        proceed=0; check=1
                        validation = converse_data[param]['check_point_input'].strip()
                        risk = get_risk_score(cc_data, converse_data)
                        print("calculated risk----> ", risk)
                        proceed = range_validations(validation, risk)
                    
                    ### checkpoint ---> calculation
                    if check_point_type=="calculation":
                        print(1.13)
                        proceed=0; check=1
                        validation = converse_data[param]['check_point_input'].strip()
                        if converse_data[param]['calculation'].strip()!='':
                            result, status, cc_data = calculate_converse(cc_data, converse_data, param)
                            print("calc-status:", result, " -- ", status)
                            if status!=0:
                                proceed = range_validations(validation, result)
                            
                    #validations---------------------------------------------------------------------------------#
                 
                #fulfillment, if any. execute when cc_data['data'][param]==[]
                if converse_data[param]['fulfilment_type'].strip().lower() == "reloaded":
                    print(1.14)
                    loop_sts = 1
                    
        
                
            #cc_data['data'][param] = [] end-----------------------------------------------------------------#        
            
            print("check=",check," ","proceed=",proceed)
            #proceed==1 ; there is no validation
            #proceed==0 ; there is a validation so, (check==1)
            #proceed==2 ; validation passed
           
                 
            if proceed in [1,2]: 
                print(1.33); #print(cc_data)
                
                if cc_data['transfer']==1:
                    print(1.34)
                    cc_data['transfer']=0
                    
                if cc_data['last_ask_param']==param:
                    print(1.35)
                    if cc_data['data'][param]==[] or cc_data['data'][param]==['p']:
                        cc_data, response, found, options, option_weight = \
                            evoluate_converse(converse_data, cc_data, param, query, tag_mix)
                        cc_data['data'][param] = list_strip(cc_data['data'][param])
                        print(1.35, "evoluation===>", cc_data, response, found, " weight= ", option_weight)
                    
                        cc_data_for_summary = cc_data
                    
                    if found == 0:
                        exval=""
                        if len(response)>0:
                            exval = response[0]
                        response = [exval + "<br>" + converse_data[param]['bot_query']]
                    
                    if cc_data['stage'] in ['q'] and response!=[]:
                        print(1.36, 'q'); break
                    
                    #user refused?
                    if found == 0 and response == []:
                        print(1.37)
                        check_fail = check_response_fail(query, param, converse_data)
                        if check_fail!=[]:
                            print("response failed in 1.352")
                            response = check_fail
                            cc_data['data'][param]=[]
                            break
            
            
                # If proceed in [1,2] ==> check for fulfilments
                
                if converse_data[param]['fulfilment_type']=='url':
                    print('1.38_Web')
                    webbrowser.open('http://127.0.0.1:5002/'+converse_data[param]['fulfilment_input'].strip())
                    ff_data['Type']=converse_data[param]['fulfilment_type']
                    ff_data['Output']='http://127.0.0.1:5002/'+converse_data[param]['fulfilment_input']
        
        
                if converse_data[param]['fulfilment_type'].lower()=='trigger'\
                and cc_data['last_answered_param']!=param:
                    print('1.38_Trigger')
                    ff_data['Type']=converse_data[param]['fulfilment_type']
                    ff_data['Output']=converse_data[param]['fulfilment_input']
#                    write_up(ff_data_path, ff_data)
                    
                
                if converse_data[param]['fulfilment_type'].lower()=='api'\
                and cc_data['last_answered_param']!=param:
                    print('1.38_API')
                    ff_data['Type']=converse_data[param]['fulfilment_type']
                       
                    fulfilment_input = replace_parameters(cc_data, converse_data[param]['fulfilment_input'])
                    fulfilment_input = ast.literal_eval(fulfilment_input) 
                    ff_data['Input']=fulfilment_input
#                    write_up(ff_data_path, ff_data)
            
            
                #calculations, if any
                if converse_data[param]['calculation'].strip()!='':
                    result, status, cc_data = calculate_converse(cc_data, converse_data, param)
                    if status!=0:
                        print(1.39)
                        cc_data['data'][param]=[result]; #store result in cc_data
                        
                        if "<calculation>" in converse_data[param]['closure_msg']:
                            print(1.391)
                            converse_data[param]['closure_msg'] = \
                                converse_data[param]['closure_msg'].replace("<calculation>",str(result))
                        
                        if "<calculation>" in converse_data[param]['bot_query']:
                            print(1.392)
                            converse_data[param]['bot_query'] = \
                                converse_data[param]['bot_query'].replace("<calculation>",str(result))
                                
                        if "<calculation>" in converse_data[param]['summary_text']:
                            print(1.393)
                            converse_data[param]['summary_text'] = \
                                converse_data[param]['summary_text'].replace("<calculation>",str(result))
                    
                    
          
                reloaded=0
                if found==2:
                    print(1.41, "yes_or_no")
                    response_key_list = ["yes", "no"]
                    for response_key in response_key_list:
                        if response_key in cc_data['data'][param]:
                            transfer_converse,transfer_chk = transfer_intent(param, converse_data, response_key, converse_map)
                            print(1.42, "transfered==>", transfer_converse)
                            if transfer_converse.strip()=="": 
                                print(1.43, "transfer empty"); break
                            cc_data['transfer']=1
                            
                            if transfer_converse == "continue":
                                print(1.44)
                                break
                            
                            elif transfer_converse == "end_converse":
                                cc_data['stage']=0
                                write_up(cc_path, cc_data)
                                response = [random.choice(cc_response["exit"])]
                                print(1.45)
                                break
                                
                            elif transfer_chk=='external':
                                print(1.46, 'external------->')
                                tag_mix = ['stmt']; #must change tagmix before calling the next intent
                                cc_data = clean_up(cc_path)
                                cc_data['check_point']=0
                                cc_data['stage']=0
                                cc_data['transfer']=1
                                write_up(cc_path, cc_data)
                                
                                new_query = converse_map[transfer_converse][0][0]; 
                                print(1.46, "new_query===>", new_query)
                                
                                response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk = \
                                    read_converse(new_query, new_query, server_path, bot_name, userid, \
                                                  sessionid, gender, ai_response, tag_mix, transfer_converse)
                                    
                                print(1.46, "reloaded===>", response_key, response, cc_data)
                                return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk 
                            
                            elif transfer_chk=='internal':
                                print(1.47, 'internal------->')
                                cc_data = clean_up(cc_path)
                                cc_data['transfer']=1
                                cc_data=cc_session_data[transfer_converse][1]
                                write_up(cc_path, cc_data)
                                
                                new_query = cc_session_data[transfer_converse][0]
                                print(1.47, "new_query===>", new_query)
                                
                                response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk = \
                                    read_converse(new_query, new_query, server_path, bot_name, userid, \
                                                  sessionid, gender, ai_response, tag_mix, transfer_converse)
                                    
                                print(1.47, "reloaded===>", response_key, response, cc_data)
                                return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
                
                if reloaded==1:
                    print(1.48); break
            
            
                # Next query
                if cc_data['last_ask_param']!=param and \
                cc_data['last_answered_param']!=param and  \
                cc_data['stage'] not in validate_stages:
                    print(1.51)
                    # make current ask in param and response with bot query
                    if converse_data[param]['bot_query'].strip()!='' and \
                    transfer_converse!='end_converse':
                        print(1.52)
                        response.append(converse_data[param]['bot_query'])
                        cc_data['last_ask_param']=param
                        cc_data['stage']='q'
                        place_holder=1
                    
                
                if converse_data[param]['info_type']=='option_list':
                    print(1.53)
                    exp_values = converse_data[param]['expected_values']
                    if len(exp_values)>0:
                        if "=" in exp_values[0]:
                            print(1.54)
                            pairs = [pair.split("=") for pair in exp_values]
                            options = [pair[0].strip() for pair in pairs]
                        else:
                            print(1.55)
                            options = exp_values
                
                if converse_data[param]['param_type'].strip().lower()!='yes_or_no' and place_holder!=1:
                    print(1.56, "closure==>")
                    if cc_data['data'][param]=='': cc_data['data'][param]=["None"]
                    cc_data, response, session_stage, dx_report = \
                    cc_closure(cc_data, cc_path, converse_data, param, ff_data_path, summary_data)
            
            # proceed actions end--------------------------------------------------------------------->
            
            
            # p or f needed for summary validations if checkpoints present
            if check==1:
                print(1.57)
                if proceed in [2]:
                    cc_data['data'][param].append('p')
                    print(1.571)
                else:
                    cc_data['data'][param].append('f')
                    print(1.572)
            
            
            if cc_data['data'][param]!=[]:
                print(1.58)
                cc_data['attempt']=0
                
            
            #breaking loop is mandatory for stepwise execution
            response = list_strip(response)
            print(param, response)
            
            if loop_sts==0:
                print(1.591)
                for rs in response: collected_response.append(rs)
                response = collected_response; print(param, response)
                if response != []: break
            
            else:
                print(1.592)
                for rs in response: collected_response.append(rs)
                
                
                
             #session summary - start
            #++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
            cdata = cc_data_for_summary["data"]; #got assigned after evaluate converse done
            print("wt==>",option_weight)
            if option_weight>0:
                risk_text = " - risk="+str(option_weight)
            else:
                risk_text = ""
                
            if converser_name in converse_summary:
                if converse_summary[converser_name]["main"] not in summary_data:
                    summary_data = summary_data + str(curtime) + "; "
                    summary_data = summary_data + str(converse_summary[converser_name]["main"]) + "; "
                    print("writing main----->", summary_data)
                    
                if param in converse_summary[converser_name]:
                    txt=""; print("summarizing...", param)
                    ct=""
                    if "f" not in cdata[param]:
                        for t in cdata[param]:
                            if t not in ["p","f","skipped"]:
                                ct = ct+","+str(t)
                                
                        v=ct.strip(",")
                        txt = converse_summary[converser_name][param]
                        txt = txt.replace("<"+param+">", v)
                        summary_data = summary_data + str(txt) + risk_text + "; "
            #++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++    
                
            
            print("loop end==>", cc_data)
        # for loop---------------------------------------------------------------------------------#
    
        
        # inside the converse data code        
        if cc_data['stage']==2 and cc_data['converse_status'] not in [1] \
        and place_holder == 0:
            print(101)
            if 'accept' in tag_mix and 'reject' not in tag_mix:
                #--closure-----------------------------------------------
                print(101.1)
                if cc_data['data'][cc_data['last_ask_param']]==[]: 
                    cc_data['data'][cc_data['last_ask_param']]=['yes']
                cc_data, response, session_stage, dx_report = \
                cc_closure(cc_data, cc_path, converse_data, cc_data['last_ask_param'], ff_data_path, summary_data)
                #--closure-----------------------------------------------
            elif len(queryx.split())<=2 and 'reject' in tag_mix:
                print(101.2)
                if cc_data['data'][cc_data['last_ask_param']]==[]:
                     cc_data['data'][cc_data['last_ask_param']]='no'
                response = [random.choice(cc_response["reject_collection"])]
                options = [p for p in cc_data['data'] if cc_data['data'][p][0] not in ['skipped','']]
                cc_data['stage']=3
            else:
                print(101.3)
                response = [random.choice(cc_response["modify_collection"])]
                options = [p for p in cc_data['data'] if cc_data['data'][p][0] not in ['skipped','']]
                cc_data['stage']=3
                            
                
        elif cc_data['stage']==3 and cc_data['converse_status'] not in [1]:
            print(102)
            cc_data['attempt']=cc_data['attempt']+1
            if 'accept' in tag_mix and 'reject' not in tag_mix:
                #--closure-----------------------------------------------
                print(102.1)
                cc_data, response, session_stage, dx_report = \
                cc_closure(cc_data, cc_path, converse_data, cc_data['last_answered_param'], ff_data_path, summary_data)
                #--closure-----------------------------------------------
            else:
                print(102.2)
                norm_seq = flatten_text(normalize(query))
                paramlist=list(converse_data.keys())                                    
                for p in converse_data:
                   paramindex=paramlist.index(p)                             
                   norm_p = flatten_text(normalize(p));print(102.2,'##',p,'cs_converse data---->')
#                   norm_q = flatten_text(normalize(converse_data[p]['bot_query']))
                   answered=0
                   for q in norm_seq.split():
                       if norm_p in norm_seq.split() or sim(q, norm_p)>=0.8: answered=1
                   if norm_p in norm_seq or answered==1 or \
                   p.lower() in query.lower() or sim(p.lower(),query.lower())>=0.8:
                        print(102.3)
                        for x in range(paramindex,len(paramlist)):                                          
                            cc_data['data'][paramlist[x]]=[]
                        cc_data['last_ask_param']=''
                        cc_data['last_answered_param']=''                                 
                        cc_data['stage']=0
                        write_up(cc_path, cc_data)
                        
                        response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk = \
                        read_converse(query, search_norm, server_path, bot_name, userid, 
                                      sessionid, gender, ai_response, tag_mix, "")
                        return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
                    
        elif cc_data['stage']==4 and response == []:
            print(103)
            if 'accept' in tag_mix  and 'reject' not in tag_mix:
                print(103.1)
                response = [random.choice(ai_response['touchbase'])]
                cc_data = clean_up(cc_path)
                write_up(cc_path, cc_data)
                session_stage=0
            elif 'reject' in tag_mix or negative_sensing(query)==1:
                print(103.2)
                if found in [2]:
                    print(103.3)
                    response = [random.choice(ai_response['anymore'])]
                    session_stage=0
                else:
                    print(103.4)
                    if cc_data['last_ask_param'].strip()!='':
                        print(103.5)
                        check_fail = check_response_fail(query, cc_data['last_ask_param'], converse_data)
                        if check_fail!=[]:
                            print("response failed in 103.4")
                            response = check_fail
                            cc_data['attempt']=cc_data['attempt']+1
                    else:
                        print(103.6)
                        response = [random.choice(ai_response['touchbase'])]
                        session_stage=0
                        cc_data['stage']=0
                        cc_data = clean_up(cc_path)
                        write_up(cc_path, cc_data)
                        
                    
            else:
                print(103.7)
                cc_data = clean_up(cc_path)
                write_up(cc_path, cc_data)
                response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk = \
                read_converse(query, search_norm, server_path, bot_name, userid, 
                              sessionid, gender, ai_response, tag_mix, "")
                return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
        #---------------------------------------------------------------------------------#
        
        #fill skipped validations
        cc_data = consolidate_params(converse_data, cc_data); 
        print("consolidate_params-->", cc_data)
        cc_data['converse_status']=0
        cc_data = match_counts(cc_data,converse_data,response);
        
        #store last completed conversation
        if cc_data['data'] != {}:
            with open(last_converse,"w") as cfile: 
                cfile.write(str(cc_data))    
                
        if cc_data['converse_status']==1 or transfer_converse=='end_converse':
            print(104)
            if cc_data['stage'] not in [2]:
                print(104.1)
                alt_data=clean_up(cc_path)
                write_up(cc_path, alt_data)
            else:
                print(104.2)
                write_up(cc_path, cc_data)
        else:
            print(104.3)
            write_up(cc_path, cc_data)
        
        ####stuck in a stage
        if cc_data["stage"] in ['q',4] and cc_data['attempt']>=3:
            cc_data['attempt']=0; print("xceeeded===>")
            response = [random.choice(cc_response["attempts_in_loop"]) + "<br>" + random.choice(cc_response["exit"])]
            response_code = last_converser_name
            cc_data = clean_up(cc_path)
            write_up(cc_path, cc_data)
            options=[]
            return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk
            
            
        #response_code handling
        rc_flag = 0
        if len(cc_data['data']) == len(converse_data): 
            rc_flag = 1; print(300)
        
        print("last param--->", last_param)
        if last_param!='' and response!=[] and response[0] == converse_data[last_param]['closure_msg']: 
            rc_flag = 1; print(301)
        
        if rc_flag == 1:
            empty_sts=0; print(302)
            for k,v in cc_data['data'].items():
                if v == []:
                    empty_sts = 1; break
            if empty_sts == 0:
                response_code = last_converser_name
    
    # if cc_data["data"]!={}:
    #     if converser_name in schedule_data:
    #         schedule_data[converser_name]["data"] = cc_data["data"]
    #         schedule_data["last_schedule"] = schedule_data[converser_name]["date"]
    #         with open(schedule_path,"w") as sfile: 
    #             sfile.write(str(schedule_data))
        
    #converser_name not empty---------------------------------------------------------------------------------#
    
    if response == []:
        options = []
        cc_data = clean_up(cc_path)
        write_up(cc_path, cc_data)
    else:
        rtxt = ""
        for rt in response:
            if rt.strip()!="":
                rtxt = rtxt+ " "+rt
        rtxt = rtxt.strip()
        response = [cquery + rtxt]
        
    if cc_data['stage']!=0:
        write_up(cc_path, cc_data)
    
    #store last options
    with open(last_options_path,"w") as ofile: 
        ofile.write(str(options))
    
        
    print("cc_out------>", response, "  --  ", cc_data, "  --  ", ff_data, "  --  ", options )
    return response, response_code, cc_data, ff_data, options, session_stage, summary_data, dx_report, risk



