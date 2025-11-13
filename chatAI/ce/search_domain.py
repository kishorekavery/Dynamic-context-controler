
from .ai_textclass import list2text, sim
from collections import Counter
from .text_preprocess import fileHandler
from .calc import struct_sim
from .use import get_embeddings, vec_sim, cos_matrix_multi, cos_score
import torch
from .text_preprocess import text_normalizer
import numpy as np
import time
from .botops import sentence_encrypter

debug=0
encoding='iso-8859-1'#assigned in few lines

def domain_filter(domain_data, search_terms):
    domain_collection={}; termmax=0
    for domain in domain_data:
        if "probs" not in domain_data[domain]: continue
        termcount=0; termlist=[]; 
        for term in search_terms:
            if term in domain_data[domain]["probs"]:
                termcount=termcount+1
                termlist.append(term)
#                print("Found in domains--->", term, "~", domain)
        
        if termcount>=termmax:
            termmax=termcount
            if termcount>termmax:
                domain_collection={domain:termlist}
            elif termcount==termmax:
                if domain not in domain_collection:
                    domain_collection[domain]=[]    
                domain_collection[domain]=termlist
#    print(domain_collection)
     
    term_list_cum=[t for domaink, domaint in domain_collection.items() for t in domaint]
    term_collection = Counter(term_list_cum)
#    print(term_collection)
    
    domain_list=[]
    if len(domain_collection)>=4:
        for domaink, domaint in domain_collection.items():
            for t in domaint:
                if t in term_collection and term_collection[t]/len(domain_collection)<=0.5:
                    domain_list.append(domaink)
    else:
        domain_list=[d for d in domain_collection]

    print("domian list-------->", domain_list)
    return domain_list
        

def get_answers(search_query,voc_list,search_terms,search_len,synset, gi_tags, stopwords, domain_data, noun_list, adj_list, verb_list, qembed_data):
    
    scoring_status=0
    
    search_query = ' ' + search_query.lower() + ' '
    tdict ={}
    tlist = []
    for c, lc in synset.items():
        for t in lc:
            t = t.lower()
            if ' ' + t + ' ' in search_query:
                tdict[' ' + t + ' '] = ' ' + c + ' '
                tlist.append(' ' + t + ' ')
    tlist.sort(reverse=True,key=len)
    
    for x in tlist:
        if x in search_query:
            search_query = search_query.replace(x, tdict[x])
    search_query = search_query.strip()
    
    qvector = get_embeddings(search_query); print("qvector-->", len(qvector))
    equery = sentence_encrypter(search_query); print(equery)
    
    gi_sts=0
    if len(search_terms)==1: 
        for k, v in gi_tags.items():
            if search_terms[0] in v: gi_sts=1
            
    sug_list={}; ans_list={}; domain_dict={}; qlist=[]

    # qe_dict={}
    # for qemb in qembed_data.split("<\emb>"):
    #     try:
    #         iqemb = qemb.split("<emb>")
    #         qe_dict[iqemb[0]] = list(iqemb[1])
    #     except:
    #         print(qemb)

   
    if gi_sts==0:
       
        for domain in domain_data:
            print("searching in....", domain)
            
            matrix=[]; quelist=[];st2=time.time()
            c=0; score=0; embed_req=1

            # print("domain data length--->", len(domain_data[domain]))
            for que, map_data in domain_data[domain].items():
                if que == "probs": continue
                score = sim(que, equery); 
                # if "data science" in domain: 
                # print(que, equery, score)
                if score>0.8:
                    embed_req = 0
                    sug_list[map_data[1]] = score
                    ans_list[map_data[1]] = map_data[0]
                    domain_dict[map_data[1]] = domain
                    scoring_status=1
                    break
                
                # print(np.array(qembed_data[que]).shape)
                matrix.append(np.array(qembed_data[que]))
                quelist.append(que)

            if embed_req == 1 and matrix!=[]:
                # print(np.array(matrix).shape, qvector.shape)
                qmatrix = np.array(matrix, dtype=float)
                qvector = np.array(qvector, dtype=float)
                qvector = qvector.reshape(1, 384)
                # qsim_data = cos_score(qmatrix, qvector)
                qsim_data = cos_matrix_multi(qmatrix, qvector.T); 
                qsim_dict={}; i=0
                for que in quelist: 
                    qsim_dict[que]=qsim_data[i]
                    i=i+1
                
                for que, map_data in domain_data[domain].items():
                    if que == "probs": continue
                    score = qsim_dict[que]
                    if score>=0.6: 
                        sug_list[map_data[1]] = score
                        ans_list[map_data[1]] = map_data[0]
                        domain_dict[map_data[1]] = domain
                        scoring_status=1
                        # print("match stats--->", map_data[1] ,search_query, "=",round(score,4))
                  
    return sug_list, ans_list, domain_dict, scoring_status