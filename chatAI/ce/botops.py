
import os, ast
from .semantics import trim_faq
from datetime import datetime
from .text_preprocess import custom_preprocess, remove_stopwords, fileHandler, text_normalizer
from .use import get_embeddings
import shutil
from collections import Counter
from .converse import load_converse
from bs4 import BeautifulSoup
import json,re
from .search_docs import searchQ_clean
# from . import s3ops
import numpy as np
import PyPDF2
import time
from pathlib import Path
# import comtypes
# from comtypes.client import CreateObject
# import comtypes.server.localserver
# from .doc_search.indexer import doc_indexing
from .doc_search.faiss_rag import initiate_indexing

from .path_collections import doc_search_path
cpath = os.path.dirname(os.path.abspath(__file__))

def csd(session_path):
    session_file=session_path+"session_data.txt"
    click_file=session_path+"click_data.txt"
    last_search=session_path+"last_search.txt"
    feedback_file=session_path+"feedback_data.txt"
    search_log=session_path+"search_log.txt"
    last_suggestion = session_path + "last_suggestion.txt"
    preque = session_path + "preque.txt"
#    stage=session_path+"/db_stage8.txt"
    
    session={'stage': 0, 'recall': 0, 'queries': [],'unanswered':[], 'answered':[], 'refused':[], 'accepted': [], 'rejected': [], 'skipped': [], 'non-domain': []}
    with fileHandler(session_file,"w") as s: s.write(json.dumps(session))
    with fileHandler(click_file,"w") as s: s.write(str({}))
    with fileHandler(feedback_file,"w") as s: s.write(str({}))
    with fileHandler(search_log,"w") as s: s.write(str(""))
    with fileHandler(last_search,"w") as s: s.write(str({}))
    with fileHandler(last_suggestion, "w") as s: s.write(str({}))
    with fileHandler(preque, "w") as s: s.write(str([]))
#    with fileHandler(stage, "w") as s: s.write(str(""))


def sentence_encrypter(sentx):
    slist = sentx.split()
    e_sentx=""
    for w in slist:
        e_sentx = e_sentx+w[0]+str(len(w))+w[-1]+"|"
    return e_sentx


def doc_indexer(text, indexlib, filename, pg_num, stopwords):
    rtext = searchQ_clean(text)
    
    for w in rtext:
        if w.lower() not in indexlib[filename]['terms']:
            indexlib[filename]['terms'].append(w)
            try:
                indexlib[filename]['embeds'].append(get_embeddings(w).tolist())
            except:
                y=0
   

    sentlist = text.split('.')
    newlist = []

    for sent in sentlist:
        newlist.append(sent)

    # if newlist != []:
        # content_embeds = get_embeddings(newlist)
        # indexlib[filename]['content'][pg_num] = {}
        # for ls, emb in zip(newlist, content_embeds):
        #     emb = emb.tolist()
        #     indexlib[filename]['content'][pg_num].update({ls: emb})
    indexlib[filename]['content'][pg_num]=newlist

    return indexlib



def doc_to_index(file, filename, indexlib, web_path, stopwords, file_format):
    indexlib[filename]={'path':web_path, 'terms':[], 'embeds':[],'content':{}}

    if file_format == "pdf":
        #pdfObj = open(filepath+'/'+filename, 'rb')
        # reader = PyPDF2.PdfReader(filepath+'/'+filename)
        reader = PyPDF2.PdfReader(file)
        npage = len(reader.pages); print("pages--->", npage)
        npage = int(npage); print(npage)
        for pg_num in range(npage):
            ipg_num = pg_num + 1;  print('pages=>', ipg_num)
            pageContent =reader.pages[pg_num].extract_text()
            print(pageContent[:20]," ------>pdf extraction done")
            S = custom_preprocess(pageContent, False)
            print("doc preprocess done")
            indexlib = doc_indexer(S, indexlib, filename, pg_num, stopwords)
            print(pg_num, '/', npage, ' - ', len(S))
     
        
    elif file_format == "html":
        npage = 1
        pg_num =1
        # index = open(filepath+'/'+filename, "r", encoding='utf-8').read()
        index = file.read()
        S = BeautifulSoup(index, 'lxml')
        S = S.text.replace("\n", " ")
        indexlib = doc_indexer(S, indexlib, filename, pg_num, stopwords)

    return indexlib



def QA_to_index(file_data,synset, gi_tags, stopwords):
    temp_dict={}; t=""; que_embed={}
    # t = fileHandler(filepath,'r').read()
    tlist = file_data.split('||'); wordlist=[]
    # print(tlist)
    for line in tlist:
        if '<>' in line:
            line = line.replace(',','')
            line = line.replace("'",'')
            line = line.replace('"','')
            d = line.strip().split('<>')
            q=d[0].strip(); a=d[1].strip()
            if q!="" and a!="":
                #voc_list must be empty assuming no spell correction required in train data
                eq = sentence_encrypter(q)
                cq, ct, cn, cl = text_normalizer(q, synset, gi_tags, stopwords, []); #print(cn)
                temp_dict[eq]=[a,cq,ct,cn,cl]
                qvector = get_embeddings(q)
                # print(qvector.shape)
                que_embed[eq] = qvector.tolist()
                for w in ct:
                    wordlist.append(w.lower())
    
    voc_freq = Counter(wordlist); wl=len(wordlist); voc_prob={}; #print(wl)
    for k, v in voc_freq.items(): voc_prob[k]=round(v/wl,5)
    return temp_dict, que_embed, voc_prob


def restore_ops(bot_name, server_path):
    restore_bot = server_path + "/restore_points/" + bot_name + "/"
    if not os.path.exists(restore_bot):
        os.makedirs(restore_bot)
    restore_point = datetime.today().strftime('%Y-%m-%d_%H-%M-%S')
    restore_path = restore_bot + restore_point + "/"
    os.makedirs(restore_path)
    return restore_path



def create_index_s3(file, file_name, file_format, method, bot_name, domains, server_path, userid):
#    folder=folder+bot_name+'/'
    file.seek(0)
    file_data = file.read()
    print('create index || bot_name--->',bot_name,'domains--->',domains)
    trg_status=[]

    # memory_path=server_path + "memory/"+userid+"/"+bot_name+"/"
    memory_path=server_path + "memory/"+bot_name+"/"

    stopwords = ast.literal_eval(fileHandler(server_path+"config/stopwords.txt","r").read())
    synset = ast.literal_eval(fileHandler(server_path+"config/synset.txt","r").read())
    gi_tags = ast.literal_eval(fileHandler(server_path+"config/gi_tags.txt","r").read())
        
    if not os.path.exists(memory_path):
        os.makedirs(memory_path)
        os.makedirs(memory_path+"config")
        # Creating botwise configuration
        for f in os.listdir(server_path+"config"):
            if f.endswith(".txt"):
                shutil.copy2(server_path+"config"+"/"+f, memory_path+"config"+"/"+f)

    # if not os.path.exists(server_path+"data_archive/" + bot_name):
    #     os.makedirs(server_path+"data_archive/" + bot_name)

    doc_index_path=memory_path + 'doc_index.json'
    if not os.path.exists(doc_index_path):
        with fileHandler(doc_index_path, 'w') as d: d.write(json.dumps({}))
   
    domain_path=memory_path + 'domain_data.json'
    embed_path=memory_path + 'embed_data.json'
    voc_path=memory_path + 'voc_list.txt'
    if not os.path.exists(domain_path):
        with fileHandler(domain_path, 'w') as d: d.write(json.dumps({}))
    if not os.path.exists(embed_path):
        with fileHandler(embed_path, 'w') as d: d.write(json.dumps({}))
    if not os.path.exists(voc_path):
        with fileHandler(voc_path, 'w') as d: d.write(str("{}"))
        
    # converse-----------------------------------------------------
    converse_index = memory_path+"/"+"converse_index.json"
    if not os.path.exists(converse_index):
        with fileHandler(converse_index, 'w') as d: d.write(json.dumps({}))
    
    converse_path = memory_path+"/"+"converse_data"    
    if not os.path.exists(converse_path):
        os.mkdir(converse_path)
    
    summary_path = memory_path+"/"+"converse_summary.txt"
    if not os.path.exists(summary_path):
        with open(summary_path,"w") as cfile: cfile.write(str({}))
        
    # converse----------------------------------------------------
    
    if method==0:
        for f in os.listdir(converse_path):
            os.remove(converse_path+"/"+f)
        
        with fileHandler(converse_index, 'w') as d: d.write(json.dumps({}))
        restore_path=restore_ops(bot_name, server_path)
        with open(summary_path,"w") as cfile: cfile.write(str({}))
        
        with fileHandler(doc_index_path, 'w') as d: d.write(json.dumps({}))
    
        with fileHandler(domain_path, 'w') as d: d.write(json.dumps({}))
        with fileHandler(embed_path, 'w') as d: d.write(json.dumps({}))


    with fileHandler(domain_path, 'r') as jf:
        domain_dict = json.load(jf)
    

    if domains not in domain_dict:
        # domain must be recorded in domain dict for pdf and closed converse as well
        domains = domains.replace(","," ")
        domain_dict[domains]={}; #len(domain_dict)
        print('new domain_recorded')

   
    if file_format=='pdf' or file_format=='html':
        print("Format----->", file_format)
        indexlib = json.loads(fileHandler(doc_index_path, 'r').read())
        web_path= doc_search_path+"/"+file_name; #print('web_path---->',web_path)

        # try:
        #     indexlib = doc_to_index(file, file_name, indexlib, web_path, stopwords, file_format);# print(indexlib); #break
        #     with fileHandler(doc_index_path, 'w') as f: 
        #         f.write(json.dumps(indexlib))
        # except Exception as e:
        #     print(e)
        #     trg_status.append(e)
        
        with open(cpath+"/doc_search/rag/data/unprocessed_docs/"+file_name, 'wb') as f:
                f.write(file_data)
        # doc_indexing()
        initiate_indexing()
        trg_status.append(file_name + " - doc files training done")     
        
        
           

        # archivepath = server_path+"data_archive/" + bot_name +"/"+  filename
        # shutil.copy2(filepath,archivepath)
        # if not os.path.exists(web_path):
        #     os.rename(file_path, web_path)
        # else:
        #     os.remove(file_path)

    
    elif file_format=='json':
        print("schema format--->", file_name)
        converser_name = file_name[:-5]
        cc_trg_status = load_converse(converser_name, file_data, server_path, bot_name, userid)
        trg_status.append(cc_trg_status)
        print("json-->", trg_status)
        # if os.path.exists(file_path):
        #     os.remove(file_path)

            
    elif file_format == "text": # .txt changed to text in upload at application.py          
        print("Q&A format--->", file_name)

        with fileHandler(embed_path, 'r') as ef:
            embed_dict = json.load(ef)

        voc_list = ast.literal_eval(fileHandler(voc_path, 'r').read())

        # qadata = fileHandler(file_path, "r").read().split("||")[0].split("<>")

        try:
            file_data = file_data.decode("utf-8")
            qadata = file_data.split("||")[0].split("<>")
        except Exception as err:
            trg_status.append("unable to read file - "+str(err))
            return trg_status

        if len(qadata)>2:
            trg_status.append("Only 2 input dimensions are allowed for Q&A training.")
            return trg_status
    
        temp_dict, que_embed, voc_prob = QA_to_index(file_data,synset, gi_tags, stopwords)
        domain_dict[domains]["probs"]=voc_prob
        
        for k,v in temp_dict.items(): 
            domain_dict[domains][k]=v

        for k,v in que_embed.items(): 
            embed_dict[k]=v
            
        for k,v in voc_prob.items():
            voc_list[k]=v
        
        with fileHandler(domain_path, 'w') as g: g.write(json.dumps(domain_dict))
        with fileHandler(embed_path, 'w') as g: g.write(json.dumps(embed_dict))
        with fileHandler(voc_path, 'w') as g: g.write(str(voc_list))
        trg_status.append(file_name + " - Q&A files training done")

        # if os.path.exists(file_path):
        #     os.remove(file_path)
    else:
        trg_status.append("File format not accepted. Allowed formats are .txt, .doc, .pdf, .json")
        
    print("Trainig status", trg_status)  
    return trg_status




# def create_index_local(folder, method, bot_name, domains, server_path, source):
# #    folder=folder+bot_name+'/'
#     print('create index || bot_name--->',bot_name,'domains--->',domains)
#     trg_status=[]
#     if os.path.exists(folder):
#         trg_status.append("schema path added")
#     else:
#         trg_status.append("schema path error - "+folder)

#     memory_path=server_path + "memory/"+bot_name+"/"

#     stopwords = ast.literal_eval(fileHandler(server_path+"config/stopwords.txt","r").read())
#     synset = ast.literal_eval(fileHandler(server_path+"config/synset.txt","r").read())
#     gi_tags = ast.literal_eval(fileHandler(server_path+"config/gi_tags.txt","r").read())
        
#     if not os.path.exists(memory_path):
#         os.makedirs(memory_path)
#         os.makedirs(memory_path+"config")
#         # Creating botwise configuration
#         for f in os.listdir(server_path+"config"):
#             if f.endswith(".txt"):
#                 shutil.copy2(server_path+"config"+"/"+f, memory_path+"config"+"/"+f)

#     # if not os.path.exists(server_path+"data_archive/" + bot_name):
#     #     os.makedirs(server_path+"data_archive/" + bot_name)

#     doc_index_path=memory_path + 'doc_index.json'
#     if not os.path.exists(doc_index_path):
#         with fileHandler(doc_index_path, 'w') as d: d.write(json.dumps({}))
   
#     domain_path=memory_path + 'domain_data.json'
#     embed_path=memory_path + 'embed_data.json'
#     voc_path=memory_path + 'voc_list.txt'
#     if not os.path.exists(domain_path):
#         with fileHandler(domain_path, 'w') as d: d.write(json.dumps({}))
#     if not os.path.exists(embed_path):
#         with fileHandler(embed_path, 'w') as d: d.write(json.dumps({}))
#     if not os.path.exists(voc_path):
#         with fileHandler(voc_path, 'w') as d: d.write(str("{}"))
        
#     # converse-----------------------------------------------------
#     converse_index = memory_path+"/"+"converse_index.json"
#     if not os.path.exists(converse_index):
#         with fileHandler(converse_index, 'w') as d: d.write(json.dumps({}))
    
#     converse_path = memory_path+"/"+"converse_data"    
#     if not os.path.exists(converse_path):
#         os.mkdir(converse_path)
    
#     summary_path = memory_path+"/"+"converse_summary.txt"
#     if not os.path.exists(summary_path):
#         with open(summary_path,"w") as cfile: cfile.write(str({}))
        
#     # converse----------------------------------------------------
    
#     if method==0:
#         for f in os.listdir(converse_path):
#             os.remove(converse_path+"/"+f)
        
#         with fileHandler(converse_index, 'w') as d: d.write(json.dumps({}))
#         restore_path=restore_ops(bot_name, server_path)
#         with open(summary_path,"w") as cfile: cfile.write(str({}))
        
#         with fileHandler(doc_index_path, 'w') as d: d.write(json.dumps({}))
    
#         with fileHandler(domain_path, 'w') as d: d.write(json.dumps({}))
#         with fileHandler(embed_path, 'w') as d: d.write(json.dumps({}))


#     with fileHandler(domain_path, 'r') as jf:
#         domain_dict = json.load(jf)
    

#     if domains not in domain_dict:
#         # domain must be recorded in domain dict for pdf and closed converse as well
#         domains = domains.replace(","," ")
#         domain_dict[domains]={}; #len(domain_dict)
#         print('new domain_recorded')
    

#     if os.path.isdir(folder):
#         trg_status.append("files collected for training")
#         i=0
#         for filename in os.listdir(folder):
#             print(filename)
#             file_format = filename[-4:].lower()

#             if file_format=='.pdf' or file_format=='html':
#                 print("Format----->", file_format)
#                 indexlib = json.loads(fileHandler(doc_index_path, 'r').read())
#                 if folder[-1]!="/": folder=folder+"/"
#                 filepath=folder+filename
#                 web_path= doc_search_path+"/"+filename; #print('web_path---->',web_path)
#                 try:
#                     indexlib = doc_to_index(folder, filename, indexlib, web_path, stopwords, file_format);# print(indexlib); #break
#                     with fileHandler(doc_index_path, 'w') as f: 
#                         f.write(json.dumps(indexlib))
#                     trg_status.append(filename + " - doc files training done")     
#                 except Exception as e:
#                     print(e)
#                     continue

#                 # archivepath = server_path+"data_archive/" + bot_name +"/"+  filename
#                 # shutil.copy2(filepath,archivepath)
#                 if not os.path.exists(web_path):
#                     os.rename(filepath, web_path)
#                 else:
#                     os.remove(filepath)

            
#             elif file_format=='json':
#                 filepath=folder+'/'+filename
#                 print("schema format--->", filename)
#                 file2write = filename
#                 converser_name = filename[:-5]
#                 cc_trg_status = load_converse(converser_name, filepath, server_path, bot_name)
#                 trg_status.append(cc_trg_status)
#                 if os.path.exists(filepath):
#                     os.remove(filepath)

                    
#             elif file_format == ".txt":
#                 filepath=folder+'/'+filename

#                 if os.path.exists(filepath):
#                     trg_status.append("file path added")
#                 else:
#                     trg_status.append("file path error")
                    
#                 print("Q&A format--->", filename)

#                 with fileHandler(embed_path, 'r') as ef:
#                     embed_dict = json.load(ef)

#                 voc_list = ast.literal_eval(fileHandler(voc_path, 'r').read())

#                 qadata = fileHandler(filepath, "r").read().split("||")[0].split("<>")
#                 if len(qadata)>2:
#                     trg_status.append("Only 2 input dimensions are allowed for Q&A training.")
#                     return trg_status
            
#                 temp_dict, que_embed, voc_prob = QA_to_index(filepath,synset, gi_tags, stopwords)
#                 domain_dict[domains]["probs"]=voc_prob
                
#                 for k,v in temp_dict.items(): 
#                     domain_dict[domains][k]=v

#                 for k,v in que_embed.items(): 
#                     embed_dict[k]=v
                    
#                 for k,v in voc_prob.items():
#                     voc_list[k]=v
                
#                 with fileHandler(domain_path, 'w') as g: g.write(json.dumps(domain_dict))
#                 with fileHandler(embed_path, 'w') as g: g.write(json.dumps(embed_dict))
#                 with fileHandler(voc_path, 'w') as g: g.write(str(voc_list))
#                 trg_status.append(filename + " - Q&A files training done")

#                 if os.path.exists(filepath):
#                     os.remove(filepath)
#             else:
#                 trg_status.append("File format not accepted. Allowed formats are .txt, .doc, .pdf, .json")

#             i=i+1; print(i, filename)

        
#     print("Trainig status", trg_status)  
#     return trg_status



def unlearn_document(doc_name, bot_name, server_path, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    if os.path.exists(memory_path):
        try:
            indexlib = ast.literal_eval(fileHandler(memory_path + 'doc_index.json', 'r').read())
        except:
            indexlib = ast.literal_eval(open(memory_path + 'doc_index.json', 'r', encoding='UTF-8').read())

        if doc_name in indexlib:
            del(indexlib[doc_name])
            # if not os.path.exists(server_path+"data_archive/" + bot_name + "/" + doc_name):
            #     os.rename(server_path+"doc_search/"+doc_name, server_path +"data_archive/"+ bot_name + "/" + doc_name)

            try:
                with fileHandler(memory_path + 'doc_index.json', 'w') as f: f.write(str(indexlib))
            except:
                with open(memory_path + 'doc_index.json', 'w', encoding='UTF-8') as f: f.write(str(indexlib))
        else:
            return "Document name not found - "+doc_name
    else:
        return "bot not found - "+bot_name
    return "Unlearn Completed !!!"


def unlearn_domain(domainx, bot_name, server_path, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    if os.path.exists(memory_path):
        domain_dict = json.loads(fileHandler(memory_path + 'domain_data.json', 'r').read())
        if domainx in domain_dict:
            del (domain_dict[domainx])
            with fileHandler(memory_path + 'domain_data.json', 'w') as g: g.write(json.dumps(domain_dict))
        else:
            return "Domain name not found - " + domainx
    else:
        return "bot not found - " + bot_name
    return "Unlearn Completed !!!"


def unlearn_cc(domainx,bot_name,server_path, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    # cc_memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/" +"converse_data"+ "/"
    cc_memory_path = server_path + "memory/" + bot_name + "/" +"converse_data"+ "/"
    cc_files = [f for f in os.listdir(cc_memory_path)]
    if os.path.exists(memory_path):
        converse_data = json.loads(fileHandler(memory_path + 'converse_index.json', 'r').read())
        if domainx in converse_data:
            del (converse_data[domainx])
            with fileHandler(memory_path + 'converse_index.json', 'w') as g: g.write(json.dumps(converse_data))
        else:
            return "converse name not found - " + domainx
        if domainx+'.txt' in cc_files:
            os.remove(cc_memory_path+'/'+domainx+'.txt')
    else:
        return "bot not found - " + bot_name
    return "Unlearn Completed !!!"


def restore_memory(bot_name, restore_point, documents, domains, server_path, userid):
    restore_path = server_path+"restore_points/"+bot_name+"/"+restore_point+"/"
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    if documents==1:
        os.rename(restore_path+"doc_index.json", memory_path+"doc_index.json")
    if domains==1:
        os.rename(restore_path+"domain_data.json", memory_path+"domain_data.json")
    return "Memory Restored Successfully"


def get_bots(server_path, userid):
    bots = []
    if userid=="":
        bots = ['test']
        return bots
    
    try:
        bots_path = server_path + "memory/"
        if os.path.exists(bots_path):
            bots = [fol for fol in os.listdir(bots_path) if fol[-4:] not in [".txt"]]
    except Exception as err:
        print(str(err))
    return bots


def get_documents(bot_name, server_path, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    documents=[]
    if os.path.exists(memory_path):
        try:
            indexlib = ast.literal_eval(fileHandler(memory_path + 'doc_index.json', 'r').read())
        except:
            indexlib = ast.literal_eval(open(memory_path + 'doc_index.json', 'r', encoding='UTF-8').read())

        for doc in indexlib:
            documents.append(doc)
    return documents


def get_cc(bot_name, server_path, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    cc_list=[]
    if os.path.exists(memory_path):
        converselib = json.loads(fileHandler(memory_path + 'converse_index.json', 'r').read())
        for cc_domain in converselib:
            cc_list.append(cc_domain)
    return cc_list


def get_archivedocs(bot_name,server_path):
    archivepath = server_path + "data_archive/" + bot_name + "/"
    documents=[]
    if os.path.exists(archivepath):
        for doc in os.listdir(archivepath):
            documents.append(doc)
    return documents



def get_domains(bot_name, server_path, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/"
    memory_path = server_path + "memory/"+ bot_name + "/"
    domains = []
    if os.path.exists(memory_path):
        domaindata = json.loads(fileHandler(memory_path + 'domain_data.json', 'r').read())
        for dom in domaindata:
            # if domaindata[dom]=={}:continue
            domains.append(dom)
    return domains



def get_restorepoints(bot_name, server_path):
    restore_path = server_path + "/restore_points/" + bot_name
    points=[]
    if os.path.exists(restore_path):
        for p in os.listdir(restore_path):
            points.append(p)
    return points


def delete_bot(bot_name, server_path, userid):
    response = {}
    if bot_name.strip().lower() == "test":
        response['message'] = "Test bot can't be deleted."
        return response
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name
    memory_path = server_path + "memory/"+ bot_name + "/"
    restore_path = server_path + "/restore_points/" + bot_name + "/"
    shutil.rmtree(memory_path)
    # shutil.rmtree(restore_path)
    response['message'] = "Bot deleted successfully"
    return response


def get_session_data(server_path, bot_name, userid):
    # memory_path = server_path + "memory/"+ userid + "/" + bot_name + "/sessions/"
    memory_path = server_path + "memory/"+ bot_name + "/sessions/"
    if os.path.exists(memory_path):
        print("checking session folders...")
        session_dict = {}; scount = 0
        session_list = sorted(Path(memory_path).iterdir(), key=os.path.getmtime, reverse=True)
        limit = 10
        session_data = {'queries':[], 'answered':[], 'non-domain':[], 'refused':[]}

        for fol in session_list:
            scount+=1
            if scount>=limit: break
            filex = str(fol)+"/session_data.txt"
            session_dict = ast.literal_eval(fileHandler(filex, "r").read()); #print(session_dict)
            for k, v in session_dict.items():
                if k in ["queries","answered","non-domain","refused"]:
                    for q in v: session_data[k].append(q)
            
        session_text = "<h6 class='text-dark'>Total Sessions: <span class='text-success'>"+str(len(session_list)) + "</span></h6>"
        for k, v in session_data.items():
            if k == "answered": k="Trained answers"
            if k == "non-domain": k="Irrelevant queries"
            if k == "queries": k="Total answered"
            if k == "refused": k="Not answered"
            v=list(set(v)); vlen = len(v)
            session_text = session_text + "<h6 class='text-dark'>" + str(k) + ": <span class='text-success'>"+str(vlen)+"</span></h6>"
            # session_text = session_text + "(count: "+str(vlen)+")"
            # for q in v:
            #     if k == 'non-domain':
            #         continue
            #     session_text = session_text + str(q)
            # session_text = session_text
            
        # with fileHandler(filex, "w") as f:
        #     f.write(str(session_dict))
    else:
        session_text = "Sessions data not available !!!"

    return session_text
    
