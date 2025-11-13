
debug=0

import ast
import numpy as np
from .ai_textclass import split_spl_chr, split_alpha_numeric, word_mix, list2text, sim, ngram_compile
from .text_preprocess import fileHandler
from .ai_nlp import remove_stopwords
from . import calc
from .use import get_embeddings, vec_sim, cos_matrix_multi
import operator
import json
import time
from math import sqrt, log, exp
from statistics import stdev, mean
from nltk import pos_tag
from numpy import dot

def searchQ_clean(uquery):
    strips = ["ing", "s", "ed", "ly", ".html"]
    uquery = uquery.lower().strip()
    uquery = split_spl_chr(uquery)
    ulist = remove_stopwords(uquery.split()); #print("search1--->", ulist)
    newQ = []
    for uw in ulist:
        if len(uw)>1:
            for s in strips:
                ls = len(s)
                if uw[-ls:] == s:
                    uw = uw[:-ls]; break
            newQ.append(uw)
    #print("search2--->", newQ)
    return newQ


def sort_by_value(dictx):
    return sorted(dictx.items(),key=operator.itemgetter(1),reverse=True)

def fd(list_content):
    fdl={}; #print("in fd function--->", list_content)
    for w in list_content:
        if w not in fdl: fdl[w]=0
        fdl[w]=fdl[w]+1
    return fdl

def cl(memory_path):
    learn_file=memory_path+"learning_data.txt"
    with fileHandler(learn_file,"w") as l: l.write("{}")
    

def update_click(doc,sessionid, bot_name, server_path, userid):
    memory_path=server_path+"memory/"+userid+"/"+bot_name
    click_file=memory_path+"/sessions/"+sessionid+"/click_data.txt"
    click_dict=ast.literal_eval(fileHandler(click_file,"r").read())
    if doc in click_dict: 
        if click_dict[doc]['last_found']!=click_dict[doc]['found']:
            click_dict[doc]['clicked']=click_dict[doc]['clicked']+1
        #allowing all other files to have one click from same search
        click_dict[doc]['last_found']=click_dict[doc]['found']
    for docx in click_dict:
        click_dict[docx]['click_rate']=click_dict[docx]['clicked']/click_dict[docx]['found']
    with fileHandler(click_file,'w') as sf: sf.write(json.dumps(click_dict))


def clean_terms(search_terms):
    clean_terms = []; ends=['s', 'ing', 'ies', 'ed']
    synset = {}
    search_terms = split_spl_chr(list2text(search_terms," ")).split()
    for w in search_terms:
        for k, vl in synset.items():
            if w in vl:
                clean_terms.append(k)
                
        for e in ends:
            if e=='s' and w[-2:]=='ss': continue
            if w[-len(e):]== e : w=w[:-len(e)]; break
        clean_terms.append(w)
    return clean_terms


def searchQ_score(newQ,newF):
    score = 0; Qterms=[]
    for w in newQ:
        if w in newF:
            score = score + 1
            Qterms.append(w)
    return score, Qterms


def cos_sim(matrix, vector):
    if matrix.shape == (0,): return [0]
    dotted = np.dot(matrix,vector)
    matrix_norms = np.linalg.norm(matrix, axis=1)
    vector_norm = np.linalg.norm(vector)
    matrix_vector_norms = np.multiply(matrix_norms, vector_norm)
    neighbors = np.divide(dotted, matrix_vector_norms)
    return neighbors


def sem_sim(a,b):
    a = np.array(a); b=np.array(b)
    result = dot(a,b).tolist()
    return result

def semantic_mathes(word_embeds, term_embeds, th):
    good_scores=[]
    term_matrix = np.array(term_embeds); print(term_matrix.shape)
    for wem in word_embeds:
        wem = np.array(wem)
        cos_scores = np.array(cos_sim(term_matrix, wem)); #print(s)
        good_scores = cos_scores[cos_scores>=th]
    return good_scores


def sortlist_files(search_norm,doc_index,bot_control, unword_list):
    filedata={}; print("in doc search-->", search_norm)

    search_embeds = [get_embeddings(w) for w in search_norm.split()]
    score = 0
    for filename, index_data in doc_index.items():
        scores = semantic_mathes(search_embeds, index_data['embeds'], 0.8)
        # newF = searchQ_clean(filename); print(newF)
        # known_terms=[]; title_terms=[]
        # print(index_data['terms'])
        #these scores are length of charecters in matched terms
        # tscore, title_terms = searchQ_score(search_norm,newF)
        # kscore, known_terms = searchQ_score(search_norm, index_data['terms']); print(kscore, known_terms)

        if len(scores):
            filedata[filename] = index_data
    print('filtered files ::', filedata.keys())
    return filedata
        

def custom_clean(txt):
    queryx = [x for x in txt.split() if word_mix(x) in ['a','an', 'as', 'n']]
    queryx = list2text(queryx," ")
    return queryx


def custom_stem(term):
    if term.endswith('ing'):
        term = term[:-3]
    if term.endswith('ed'):
        term = term[:-2]
    temp = term
    for p in temp:
        if not p.isalpha() and not p.isdigit():
            term = term.replace(p,"")
    return term


def sortlist_results(filedata, search_result, support_data, session, bot_control,search_norm,stopwords,synset,embed_map):
    top_sentences=[]; scoring_status = 0

    # gen_term = ["document", "sample", "example", "reference", "project", "source", "file", "content", "articles", "material", "doc"]
    # for gt in gen_term: search_norm = search_norm.replace(gt, "")
    search_terms = search_norm.split()
    search_len = len(search_terms)
    search_embeds = get_embeddings(search_norm)

    doc_score={};que_count=0;st=time.time()
    for filename, index_data in filedata.items():

        fscore=0
        for term in search_terms:
            if term in filename.lower():
                fscore = fscore + 1
        
        score_dict={};
        for pgno, sentences in index_data['content'].items():
#
            if pgno == 'title': continue
#             if type(sentences)==list:continue

            sent_no = 0; sent_embeds=[]
            for sent in sentences:
                # if sent.lower() not in newsentlist:continue
                #sentence level------------------------------------------------------------------------------------------------    
                sent_no = sent_no + 1
                                
                # Org_sent = sent
                # Org_sent_lower = Org_sent.lower()
                
                sent = sent.lower().strip()
                sent = split_spl_chr(sent)
                sent = split_alpha_numeric(sent)
                sent = custom_clean(sent)
                
                sent_embeds.append(get_embeddings(sent))
            
           
            scores = cos_sim(np.array(sent_embeds), np.array(search_embeds))
            scorlen = len(scores); print("sentences--->", scorlen)
            for i in range(scorlen):
                if scores[i]>0.7:
                    scoring_status=1
                    # embeds.append(np.asarray(embed))
                    # map data - document level memory
                    s = max(i-5, 0)
                    e = min(i+5, scorlen-1)
                    score_dict[str(pgno) + "||" + str(sentences[s:e])] = scores[i]
                 
                #sentence level------------------------------------------------------------------------------------------------
       
        
        #document level score update
        for k, score in score_dict.items():
            doc_score[filename + "||" + index_data['path'] + "||" + k] = score

        #document level-----------------------------------------------------------------------------------------------------
        
    # multiple page priority #######################################################
    print('sent_no::',que_count) ;et=time.time()
    print('time for big for loop::',et-st)	
    # both sentences and page no must be sorted by same scores
    doc_score_data = sort_by_value(doc_score);
    print("ranked results------->", len(doc_score)); 
    
    if len(doc_score_data)>0:
        score_max = doc_score_data[0][1]
        
    results_per_doc=10; min_conf = 0.5;doc_for=time.time()
    for key, score in doc_score_data:
        norm_score = score/score_max

        if norm_score>min_conf:
        
            key = key.split("||")
            filename = key[0]
            path = key[1]
            pgno = key[2]
            sent = key[3]
            
            if filename not in search_result['search']: 
                search_result['search'][filename] = \
                    {'content':{}, 'path': "", 'page_score':[], 'page_order':[]}
                    
            if len(search_result['search'][filename]['page_score'])>=results_per_doc: 
                continue
        
            dupe=0
            for pg, sentx in search_result['search'][filename]['content'].items():
                if sim(sentx,sent)>0.8: dupe=1
                
            if dupe==0:
                if str(pgno) not in search_result['search'][filename]['page_order']:
                    search_result['search'][filename]['page_order'].append(str(pgno))
                    search_result['search'][filename]['content'][str(pgno)] = sent
                    search_result['search'][filename]['path'] = path
                    search_result['search'][filename]['page_score'].append(norm_score)
                    top_sentences.append(sent)
            
    # multiple page priority #######################################################
   
    #normalize document score with page score
    for filename in search_result['search']:
        pgscores = search_result['search'][filename]['page_score']
        m = max(pgscores)
        d = mean(pgscores)
        support_data[filename] = 2*(m*d)/(m+d)
    print('sortlisted results-->',len(search_result.keys()))
    return search_result, support_data, top_sentences, scoring_status



def get_associations(top_sentences, search_terms, bot_control, ai_response, stopwords):
    #getting association lists                             
    addterm=""; assdict={}; associated_terms=""; conj=" "
    if top_sentences!=[]:
        #multiple phrase suggestions
        for st in top_sentences:
            stword=remove_stopwords(st.lower().split())
            for w in search_terms:
                if w not in stword: continue
                assdict[list2text(stword[stword.index(w):stword.index(w)+3], conj)]=len(stword)
        assdict=sort_by_value(assdict)
#        print("get_associations===>",assdict)
        t=0 
        for ass, val in assdict:
            if t>3: break
            ass = ass.strip()
            if ass!="":
                for w in ass.split():
                    if word_mix(w) not in ['a','an','n','as','ans'] or (len(w) == 1 and w not in ['a','i']):
                        ass = ass+" "
                        ass = ass.replace(w+" ","")
                associated_terms = associated_terms + ass +"...  "+"<br><br>"
                t=t+1
        addterm=associated_terms
#        print("addterms--->", addterm)
    return addterm
    

def relevance_algo(session, search_result, sterms, feedback, support_data, \
                   click_dict, click_file, search_terms, search_len, search_query, bot_control):
    if debug == 1: print("1score_data-->", support_data)
    low=""; sterms=list2text(sterms," ")
    # score update from feedback - sterms on top
    for kw, fb_data in feedback.items():
        if kw in sterms:
            for filename in search_result['search']:
                if filename in fb_data:
                    pre_score=support_data[filename] + (fb_data[filename]*0.5)
                    support_data[filename] = pre_score
                    if support_data[filename]<float(bot_control["th_rollback_score"]["value"]):
                        low="I have no other options to suggest. "
                        support_data[filename]=pre_score
                    
    #update search results in search data
    for doc in search_result['search']:
        if doc not in click_dict: click_dict[doc]={'last_found':0, 'found':0, 'clicked':0, 'click_rate':0}
        click_dict[doc]['found']=click_dict[doc]['found']+1
    with fileHandler(click_file,'w') as sf: sf.write(json.dumps(click_dict))                    

    hclick=0
    for doc in search_result['search']:
        #update score with click rate
        if doc in click_dict: 
            if debug == 1: print(0.51, 'doc in click data')
            support_data[doc]=support_data[doc]*(click_dict[doc]['clicked']+1)
            if click_dict[doc]['clicked']>=float(bot_control["th_click_preferance"]["value"]): hclick=1; #print('hclick=1')
            
        # score update for document name
        fname = split_spl_chr(doc.lower())
        #if debug == 1: print("filematch check", fname, search_terms)
        for term in search_terms:
            if term in fname:
                if debug == 1: print(0.52,'term in filename')
                support_data[doc]=support_data[doc] + (search_len*float(bot_control["wt_file_name"]["value"]))

        # score update for document version
        for n in range(10):
            if "v" + str(n) in doc.lower():
                if debug == 1: print(0.53, 'term in file version')
                support_data[doc]=support_data[doc] + (n*float(bot_control["wt_file_version"]["value"]))

    #ranking of search results based on score 
    search_data=search_result['search']
    search_result['search']={}
    support_data = sort_by_value(support_data)
    if debug == 1: print("2score_data-->", support_data)
    
    #$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
    score_th=0; pref=""; info=""; l=0; log_data=""
    limit=float(bot_control["th_results_limit"]["value"])
    for k, v in support_data:
        if v>float(bot_control["th_high_score"]["value"]) and session['recall']==0 and hclick==0:
            score_th=float(bot_control["th_subsequent_rate"]["value"]); break
    if session['recall']==1: 
        limit=float(bot_control["th_maximum_results"]["value"])
        info="I assume these results are relevant.<br><br>"
    
        
    for k, v in support_data:
        if v>=score_th:
            l=l+1
            if k in click_dict and hclick==1:
                if click_dict[k]['clicked']>=float(bot_control["th_click_preferance"]["value"]):
                    pref="<br><br>Note: Results are filtered based on your past preferences."
                    search_result['search'][k]=search_data[k]; 
                    search_result['search'][k]['score']=v; 
                else:
                    search_result['filtered'][k]=search_data[k]; 
                    search_result['filtered'][k]['score']=v; 
            else:
                search_result['search'][k]=search_data[k]; 
                search_result['search'][k]['score']=v; 
            log_data=log_data + "doc" + " || " + search_query + " || " + str(k) + " || " + str(v) + "\n"
            search_result['source_type']='doc'
            if search_result['score']==0: search_result['score']=v
            if l==limit: break
    #$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
    if search_result['search']=={} and search_result['filtered']!={}:
        search_result['search'] = search_result['filtered']
        search_result['filtered']={}
    if search_result['filtered']=={}: pref=""
    return session, search_result, support_data, log_data, info, pref, low
                



