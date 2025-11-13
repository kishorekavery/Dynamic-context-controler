import os, ast, random, json, re, requests, json
# from .fss import instant_training, call_llm

from .ai_textclass import word_mix, list2list_sim, sort_by_value, list2text, sim
from .ai_nlp import postag, unwords
from .ai_text2num import text2num

from .semantics import sure, learn_env, check_conflicts, check_semantics
from .gi_context import validate_tags,  tag_txt, map_list
from .staging import chat_flow

from .text_preprocess import text_normalizer, fileHandler
from .search_docs import sortlist_files, sortlist_results, get_associations, relevance_algo
from .search_domain import get_answers
from .botstats import stats_check
from .botops import csd, sentence_encrypter
from .calc import check_relevance
from .converse import read_converse
from .custom_schema import custom_schema_check
from .cc_response import cc_response
from .common import doc_intent
from .llm.prompt import convert_to_html
#from .converse_cdf import converse_check
# from .doc_search.retreiver import search_context
from .doc_search.faiss_rag import search_faiss
from .llm.llm_util import invoke_llm
# from.llm.conv_hist import conversational_rag_chain
debug=1


encoding='iso-8859-1'#assigned in few lines

def search(user_query, userid, bot_name, sessionid, gender, doc_index, domain_data, config, path_data, embed_map, qembed_data, sources,api_handler_id):
    print(domain_data)
    direct_to_docsearch = 0
    enable_docsearch = 1
    
    server_path = path_data["server_path"]
    static_dir = path_data["static_dir"]

    if "Documents" not in sources:
        enable_docsearch = 0
        
    if sources == ['Documents']:
        direct_to_docsearch = 1


    summary_to_store=""; risk_data={}; risk_report="|| "; summary_to_share=""

   

    search_data = user_query.split("<context>")
    org_query = search_data[0]
    search_query = org_query.replace("?", "").strip().lower()
    custom_context=""
   

    # access_point = datetime.today().strftime('%Y-%m-%d_%H-%M-%S')
    search_result = {'query': [user_query], 'userid':userid, 'chat': [], \
                     'next_search':{},'search': {}, 'filtered': {}, \
                     'response_status': 0, 'domain': {}, 'response_code':0, \
                     'ff_data':{}, 'options':[], 'meta_data':{}, 'source_type':'', \
                     'score':0,'sessionid':sessionid, 'hist_data':{}, \
                     'summary':"", 'risk_data':{}, 'risk_report':"", 'dx_report':{}, \
                     'bot_name':bot_name,'api_handler_id':0, 'mr_data':{}}
    
    search_result['mr_data']['Schema'] = search_result['chat']
    support_data = {};filedata = {}; cc_dd=0; scoring_status = 0;
    
    ## chat environment settings------------------------------------------> start
    stopwords = config["stopwords"]
    synset = config["synset"]
    ai_response = config["ai_response"]
    bot_control = config["bot_control"]
    gi_tags = config["gi_tags"]
    context_map = config["context_map"]
    
    memory_path = server_path + "memory/" + bot_name + "/"
    session_path = memory_path + "sessions/" + sessionid + "/"; #print(session_path)
    user_path = memory_path+"/users/"+userid + "/"
   

    if not os.path.exists(session_path):
        os.makedirs(session_path)
        csd(session_path)
    
    if not os.path.exists(user_path):
        os.makedirs(user_path)
    
    hist_file=session_path+"/"+"hist.txt"
    # if not os.path.exists(hist_file):
    #     with open(hist_file,'w') as h: h.write("{}")
    # hist_data=ast.literal_eval(fileHandler(hist_file, 'r').read())
    hist_data={}   
   

    voc_list=[]
    voc_path=memory_path + 'voc_list.txt'
    if os.path.exists(voc_path):
        voc_list = ast.literal_eval(fileHandler(voc_path, 'r').read())
    
    learn_file = memory_path + "learning_data.txt"
    if not os.path.exists(learn_file):
        with fileHandler(learn_file, 'w') as d: d.write(json.dumps({}))
    learn_dict = ast.literal_eval(fileHandler(learn_file,"r").read())

    learn_gi = memory_path + "learning_gi.txt"
    if not os.path.exists(learn_gi):
        with fileHandler(learn_gi, 'w') as d: d.write(json.dumps({}))
    gi_dict = ast.literal_eval(fileHandler(learn_gi, "r").read())

    no_resp = memory_path + "no_response.txt"
    if not os.path.exists(no_resp):
        with fileHandler(no_resp, 'w') as d: d.write(json.dumps([]))
    no_resp_list = ast.literal_eval(fileHandler(no_resp, "r").read())

    
    session_file = session_path + "session_data.txt"
    click_file = session_path + "click_data.txt"
    last_search = session_path + "last_search.txt"
    feedback_file = session_path + "feedback_data.txt"
    search_log = session_path + "search_log.txt"
    last_suggestion = session_path + "last_suggestion.txt"
    
    
    session=ast.literal_eval(fileHandler(session_file,"r").read())
    click_dict=ast.literal_eval(fileHandler(click_file,"r").read())
    lsearch=ast.literal_eval(fileHandler(last_search,"r").read())
    feedback=ast.literal_eval(fileHandler(feedback_file,"r").read())
    
    noresp_stage = session['stage']
    if debug == 1:print('In stage--->', session['stage'])
    if debug == 1:print('In recall--->', session['recall'])
    ## chat environment settings------------------------------------------> end
    
    poslist = postag(search_query)
    if debug == 1:print('pos--->',poslist)
    

    search_query, search_terms, search_norm, search_len = \
    text_normalizer(search_query, synset, gi_tags, stopwords, voc_list)
    unword_list = unwords(search_query); 
    if debug == 1:print("unword--->",unword_list)



    if custom_context=="":
        
        ### instant learning
        # train_data = org_query.split("<>"); print(train_data)
        # if train_data[0].lower() == "i.train":
        #     domx = train_data[1]
        #     quex = train_data[2]
        #     ansx = train_data[3]
        #     try:
        #         domain_data, qembed_data = instant_training(domx, quex, ansx, bot_name, server_path)
        #         search_result["chat"] = ["Training done and updated"]
        #         return search_result
        #     except Exception as err:
        #         search_result["chat"] = ["unable to train.- "+str(err)]
        #         return search_result

            
        
        domains=""
        for dom in domain_data: domains=domains+", "+dom
        domains=domains.strip(",")
        search_space=" "+search_query.strip().lower()+" "
        repdict={" u ":" you ", " r ":" are ", " ur ":" your "}
        for k, v in repdict.items():
            search_space = search_space.replace(k, v)

        # identify doc intent and move to doc search
        for d in doc_intent:
            if d in search_query:
                direct_to_docsearch = 1; break

        ktext=['what can you do', ' what is your knowledge', 'what you know', 'what do you know']
        for k in ktext:
            if k in search_space:
                search_result['chat'] = ["My knowledge is limited to the data/documents uploaded. Please talk to the application admin for more details."]
                search_result['mr_data']['Schema'] = search_result['chat']
                break


        try:
            if "calculate" in search_query:
                calc = search_query.replace("calculate","").strip()
                search_result["chat"] = ["calculated answer is: "+str(eval(calc))]
                search_result['mr_data']['Schema'] = search_result['chat']
                return search_result
        except:
            pass

        #conver to number in figures
        #search_query = text2num(search_query)
        
        
        # Reporting / stats response
        stats = stats_check(search_query, bot_name, server_path, userid)
        if stats!=0:
            search_result['chat']=[str(stats)]
            search_result['mr_data']['Schema'] = search_result['chat']
            return search_result
    
        #tagging
        tag_mix=[t for t in set(tag_txt(search_query, gi_tags))]
        for g_tag in ["greet", "thank", "intro", "profile", "redirect"]:
            print(tag_mix, [g_tag])
            if tag_mix == [g_tag]:
                search_result['chat'] = [random.choice(ai_response[g_tag])];
                search_result['response_status'] = 1
                return search_result
            
        
        if debug == 1:print('tags--->',tag_mix)
        #only for these tags response_status to be = 1
        cau_tags = ["accept", "reject", "bye", "thank", "greet","profile"]
        for tag in cau_tags:
            if tag in tag_mix and len(tag_mix)<=2:
                search_result['response_status'] = 1
                enable_docsearch = 0
                break
            
        if 'accept' in tag_mix:
            if 'quest1' in tag_mix or 'quest2' in tag_mix or len(unword_list)>0:
                tag_mix.remove('accept')
        
        if debug == 1:print('search_query=>pre-processed & spell corrected--->',search_query)
        if debug == 1:print('search_terms=>stopwords, b_tags & spl chr removed--->',search_terms)
        if debug == 1:print('normalized unique text--->',search_norm)
        
        noun_list=[]; adj_list=[]; verb_list=[]
        for w,t in poslist:
            if w in search_terms:
                if "NN" in t: noun_list.append(w)
                if t in ["JJ", "RP"]: adj_list.append(w)
                if "VB" in t: verb_list.append(w)
        if debug == 1:print("nouns-->",noun_list)
        if debug == 1:print("adjuctives-->",adj_list)
        if debug == 1:print("verbs-->",verb_list)
        
        # early validations-------------------------------->start
        if search_query == "" or len(search_query.strip()) == 0:
            search_result['chat'] = [random.choice(ai_response["empty"])]
            search_result['mr_data']['Schema'] = [random.choice(ai_response["empty"])]
            if debug == 1: print("Empty Input--->")
            return search_result
            
        
        #conflicts
        if search_result['chat']==[]:
            conflict = check_conflicts(search_query)
            if conflict == 1:
                if debug == 1:print("found conflict")
                search_result['chat']=[random.choice(ai_response["switch"])+random.choice(ai_response["anymore"])]
                search_result['mr_data']['Schema'] = [random.choice(ai_response["switch"])+random.choice(ai_response["anymore"])]
                return search_result
        # early validations-------------------------------->end
        
        
        # Closed converse ================================================================>
        if session['stage'] in [0,1] and 'Trained Schema' in sources:
            response_from_cc, response_code, cc_data, ff_data, options, session_stage, summary_to_store, dx_report, risk = \
            read_converse(org_query, search_norm, server_path, bot_name, userid, sessionid, gender, ai_response, tag_mix,"")
            print("options>>>>>>>>", options)
            response_from_cc = [resp.replace("#",",") for resp in response_from_cc]
            #print("summary_to_store------------------>", summary_to_store)
            
            for resp in summary_to_store.split(";"):
                if "risk=" in resp:
                    risk_key = resp[:resp.find(" - risk=")]
                    risk_val = resp[resp.find("risk="):].split("=")[1]
                    risk_data[risk_key]=risk_val
                    risk_report = risk_report + risk_key.replace(":", " | ") + " | " + risk_val + " ||"
                    summary_to_share = summary_to_share + risk_key + ";"
                else:
                    summary_to_share = summary_to_share + resp + ";"
                    
            ## remove summary output
            summary_to_share = ""


            if debug == 1:
                print("from cc===>", response_from_cc)
                print("cc_data in chat===>", cc_data)
                print("");print("");print("")
                
            if cc_data['converse_status'] == "New":
                hist_data = {}
            
            #all fulfilment should be executed here
            response_from_cc = custom_schema_check(response_code, ff_data, response_from_cc)

            search_result['response_code'] = response_code
            search_result['options'] = options
        
            if session_stage in [2]:
                print("response from in stage 2 = []") 
                response_from_cc=[]
                
            if response_from_cc!=[]:
                search_result['ff_data'] = ff_data
                search_result['chat'] = response_from_cc
                search_result['response_status'] = 1
                search_result['meta_data'] = cc_data
                search_result['risk_score'] = risk
                search_result['summary'] = summary_to_share
                search_result['risk_data'] = risk_data
                search_result['risk_report'] = risk_report
                search_result['dx_report'] = dx_report
                session['stage'] = session_stage;cc_dd=1
                search_result['mr_data']['Schema'] = search_result['chat']
                if response_code!=0: session['stage']=0
                return search_result
        # ================================================================================>
    
        
        if word_mix(search_query).strip() in ['a','an','as','ans'] \
        and map_list(['accept','reject'], tag_mix, 1) != 1:
            
            if search_len<=2 and "sorry" in search_norm: 
                search_result['chat'] = [random.choice(["No problem, I am here to help you!", "It's ok, I am gald to help you!"])]
                search_result['mr_data']['Schema'] = search_result['chat']
                return search_result
        
            if debug == 1:print('qualified to search')
            
        #repeated quetions
            # if len(session['queries'])>4:
            #     if len([q for q in session['queries'] if q==search_query])>=3:
            #         search_result['chat'] = [random.choice(ai_response["repeat"])+" "+random.choice(ai_response["anymore"])]
            #         session["stage"]=2
            #         session['queries']=[q for q in session['queries'] if q!=search_query]
            
            # print("queries------->", sessionid, session['queries'])
            combined_query = org_query
            query_json_str = {"present_query":org_query}
            seslen = len(session['queries'])
            if seslen>0:
                if seslen > 5: seslen = 5
                query_json_str["past_queries"] = str(session['queries'][-seslen:])
                combined_query = str(query_json_str)
            session['queries'].append(org_query)

            #from learning
            # if search_result['chat']==[]: 
            #     for que, ans in learn_dict.items():
            #         if que==search_norm:
            #             if debug == 1: print("From Learning--->", ans)
            #             learned="<br><br>"+"FYI: I have learned this from past conversations."
            #             session['stage'] = 1
            #             search_result['chat']=[ans+learned]
            #             search_result['response_status'] = 1
            
            # response = "No response"
            # print('response--->',response)
            # chat_json = os.path.abspath(os.path.curdir())+"chat.json"
            # with open(chat_json,'r') as f: 
            #     history = json.loads(f)

            # if history != '':
            #     try:
            #         history = json.loads(history)
            #     except (ValueError, json.JSONDecodeError) as e:
            #         print(f"Error parsing search_log: {e}")
            #         history = {}

            # log_len = len(history['llm_response'])            
            # print('log_len--->', log_len)

            # if log_len > 0:
            #     past_response = search_log['llm_response'][-1]
            #     print("past_response from list", past_response)
            # else:
            #     past_response = response
            #     print("default_past_response")

            response = "No response"

            chat_json = os.path.join(os.path.abspath(os.path.curdir), "chat.json")

            # Load existing history or initialize if not present
            try:
                with open(chat_json, 'r') as f:
                    history = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                history = {'llm_response': []}

            # Determine the past response
            past_response = history['llm_response'][-1] if history['llm_response'] else response
            print("past_response--->",past_response)

            

            conf=""
            if search_query not in session['accepted']:
                conf="<br><br>" + "<b>"+random.choice(ai_response["uat"])+"</b>"


            
            
            if direct_to_docsearch == 0 and 'Q&A' in sources:
                #from domain csv
                ######################################################################################
                
                if search_result['chat']==[]:
                
                    #values from config--------------
                    th_sug = float(bot_control["th_suggestion_confidence"]["value"])
                    th_con = float(bot_control["th_conversation_confidence"]["value"])
            
                    score_diff = 0.05
                    
                    #---------------------------------------------------------------------#
                    ################# Switch between models ###############################
                    if debug == 1:print("search with: ", search_terms)
                    _sl, _al, _dd, scoring_status = \
                    get_answers(search_query,voc_list,search_terms,search_len,synset, gi_tags, \
                                stopwords,domain_data, noun_list, adj_list, verb_list, qembed_data)
                    
                    #######################################################################
                    #---------------------------------------------------------------------#
                    
                    sug_list={}; ans_list={}; domain_dict={}
                    for k, v in _sl.items():
                        if k not in sug_list: sug_list[k]=_sl[k]
                        if k not in ans_list: ans_list[k]=_al[k]
                        if k not in domain_dict: domain_dict[k]=_dd[k]
                    if debug == 1:print("primary===> suggestion",len(_sl))
        
        
                    if debug == 1:print("total suggestions--->", len(sug_list))
                    if len(sug_list)>0:
                        ranked = [(sug, score) for sug, score in sort_by_value(sug_list).items()]
                        if debug == 1: print("top ranked===>", ranked[:2])
                        
                        sug1, score1 = ranked[0]; 
                        if debug == 1:print("s1--->",score1)
                        monopoly = 0
                        if len(ranked)>1:
                            sug2, score2 = ranked[1]; 
                            if debug == 1:print("s2--->",score2)
                            score_ratio = abs(score1-score2)/min(score1,score2);
                            if debug == 1:print("ratio--->", score_ratio)
                            if score2<0.85 and score1>0.85: monopoly = 1
                            if debug == 1:print("score ratio==>",score_ratio)
                        else:
                            score_ratio = 1
                            monopoly = 1
                            
                            
                        if (score1>=th_con and score_ratio>score_diff) \
                        or (score1>=th_con and monopoly==1) or score1>=0.85:
                            if debug == 1:print("Confident--->", score1)
                            # add confirmation questions for applicable domains
                            search_result['chat'] = [ans_list[sug1]]
                            search_result['mr_data']['Schema'] = search_result['chat']
                            # search_result['chat'] = [ans_list[sug1]+conf]
                            log_data = "faq" + " || " + domain_dict[sug1] + " || " + search_query + " || " + search_result['chat'][0] + " || " + str(score1) + "\n"
                            search_result['domain'][domain_dict[sug1]] = sug1
                            search_result['source_type']='faq'
                            search_result['score']=score1
                            search_result['response_status'] = 1
                                
                            session['stage']=1
                            session['recall'] = 0
                            session['answered'].append(search_query)
                            enable_docsearch = 0
                            with fileHandler(search_log, "a") as ls: ls.write(json.dumps(log_data))
                            if debug == 1: print('domain match-->', sug1)
                            
                            #updating last search - search_norm on top and check if result is from faq
                            lsession={}
                            lsession[search_norm]=[sug1, ans_list[sug1]]
                            with fileHandler(last_search,"w") as ls: ls.write(json.dumps(lsession))
                            
                        elif score1>th_sug:
                            if debug == 1:print("Less Confident--->", score1)
                            last_sug={'sug':{}, 'ans':{}}
                            sortlist={}; sortans={}
                            sug_set=""; singleq=""; l=0; max_sug=float(bot_control["th_maximum_suggestions"]["value"])
                            
                            for sug,score in ranked:
                                if score > th_sug:
                                    l=l+1; singleq=sug
                                    sug_set=sug_set+str(l)+"."+sug
                                    if domain_dict[sug] not in search_result['domain']:
                                        search_result['domain'][domain_dict[sug]]=[]
                                    search_result['domain'][domain_dict[sug]].append(str(l)+"."+sug)
                                    sortlist[str(l)]=sug
                                    sortans[sug]=ans_list[sug]
                                    if l>=max_sug or len(sug_list)<max_sug: break
                                    sug_set=sug_set+"<br>(Or)<br>"
                            #if len(domainlist)>1 and len(set(domainlist))!=1: 
                            if len(search_result['domain'])>1:
                                search_result['response_code']=11
                            sug_set=sug_set.strip("<br>(Or)<br>")
                            pre=random.choice(ai_response["aboutto"])
                            if l>1:
                                search_result['chat'] = [pre+"<br><br>"+sug_set+"<br><br>"+"Please choose relevant one."]
                                search_result['mr_data']['Schema'] = search_result['chat']
                            elif l==1:
                                search_result['chat'] = [pre + "<br><br>" + singleq]
                                search_result['mr_data']['Schema'] = search_result['chat']
                            search_result['response_status'] = 1
                            if debug == 1: print('suggestions match-->')
                            session['stage']=6
                            session['recall']=0
                            session['refused'].append(search_query)
                            last_sug={'sug':sortlist, 'ans':sortans}
                            with fileHandler(last_suggestion,"w") as lf: lf.write(json.dumps(last_sug))
                        else:
                            if search_len <= 1 and search_norm not in ["ok","oh","fine","done","do","yes","no","good","bad"]:
                                search_result['chat'] = [random.choice(["Please brief your query, Couldn't understand it.", "Request you to elaborate your query, I am unable to understand."])]
                                search_result['mr_data']['Schema'] = search_result['chat']
                                return search_result
            
                
                ######################################################################################

            
            if 'accept' in tag_mix or 'reject' in tag_mix:
                if search_len==1:
                    enable_docsearch=0

            print("before doc search----->", enable_docsearch, cc_dd, search_result['chat'] )
            # document search
            if enable_docsearch==1 and cc_dd==0 and search_result['chat'] == []:
                print("In doc search--->")
                file_data, page_data , file_data_2= search_faiss(search_query)
                pre_text = '<h5>Document Results:</h5>'+ file_data+"<br>"
                summary_data = page_data
                if file_data.strip() != "" and api_handler_id==0:
                    pre_text = '<h5>Document Results:</h5>'+ file_data+"<br>"
                    # summary = summarize(page_data)
                    search_result['api_handler_id'] = 1
                    if file_data.strip().split()[0] != "No":
                        search_result['chat'] = ["Found matching context in "+ file_data + "<br>I would take few more seconds to analyze the context. Please wait....."]
                        search_result['mr_data']['file_data'] = file_data_2
                    else:
                        search_result['chat'] = [" No direct files found <br>Checking my Knowledge Base. Please wait....."]
                    # logging(session,session_file,feedback,feedback_file);
                    return search_result
                # elif api_handler_id == 1:
                #     search_result['api_handler_id'] = 3
                #     search_result['chat'] = ["2nd API CALL"]
                else:
                    print("query to llm------------>", combined_query)
                    print("summary---->",summary_data)
                    print('Past_response--->',past_response)
                    print("1")
                    llm_response = invoke_llm(summary_data, combined_query, past_response = str(past_response))
                    print("2")
                    
                    # llm_response = conversational_rag_chain.invoke(    
                    #                         {"input": combined_query[-1]},
                    #                         config={
                    #                             "configurable": {"session_id": "abc123"}
                    #                         },  # constructs a key "abc123" in `store`.
                    #                     )["answer"]
                
                    search_result['chat'] = [pre_text
                                            +"<p>"+convert_to_html(str(llm_response))+"</p>"]
                    print("3")
                    search_result['api_handler_id'] = 2
                    print("4")
                    search_result['mr_data']['llm_response'] = str(llm_response)
                    print("5")
                    logging(session,session_file,feedback,feedback_file);
                    print("6")
                    
                    # search_log = fileHandler (search_log_file,'r').read()
                    # if search_log == "{}":
                    #     search_log = {'llm_response':[]}
                    # response_data = search_log['llm_response'].append(str(llm_response))
                    # print("response_data",response_data)
                    # with open(search_log_file, 'w') as s:
                    #     json.dump(response_data, s)    
                    # Append the new response to the history
                    history['llm_response'].append(llm_response)

                    # Write the updated history back to the file
                    with open(chat_json, 'w') as f:
                        json.dump(history, f) 
                    return search_result
                
                # search_result['mr_data']['file_data'] = file_data2
                # search_result['mr_data']['llm_response'] = str(llm_response)
            
        ######################################################################################################################
        search_result, session, feedback, reload = \
            chat_flow(session, session_path, memory_path, search_result, tag_mix,
                lsearch, feedback, search_query, ai_response)
        ######################################################################################################################
        
        if reload!=0 and search_query[-1]!="*":
            if debug == 1:print("*******reload*********")
            with fileHandler(session_file, "w") as s: s.write(json.dumps(session))
            search_result=search(reload, userid, bot_name, sessionid, gender, doc_index, domain_data,config, server_path, embed_map, qembed_data, sources, api_handler_id)
            session['stage']=search_result['stage']
            session['recall']=search_result['recall']
        search_result['stage']=session['stage']
        search_result['recall']=session['recall']
        
        if debug == 1:print("scoring_status = ",scoring_status)   
        if debug == 1:print("final checks--->", search_result['chat'] )
        
        # if search_result['chat'] == []:
        #     # validate tags
        #     if search_len < 4 and scoring_status==0:
        #         search_result = validate_tags(search_result, tag_mix, session,  context_map, ai_response);
        #         if search_result['chat'] != []:
        #             session['stage'] = 0
        #             if debug == 1: print("response from tags--->", tag_mix)
        #             logging(session,session_file,feedback,feedback_file);
        #             return search_result
                    
        
        if search_result['chat'] == []:
            # personal capability        
            if poslist[0][0] in sure and session['recall'] == 0 \
                        and poslist[1][0] == 'you' and poslist[2][1] == 'VB':
                search_result['chat'] =  [random.choice(ai_response["mylimit"])]
                if debug == 1: print("capability check?")
                search_result['search'] = {}
                session['stage'] = 0
        
        if search_result['chat'] == [] and search_result['search']=={}:
            search_result['chat'] = [random.choice(ai_response["non_domain"])]
            # search_result['chat'] = [call_llm(org_query, custom_context)]
            # search_result['chat'] = [invoke_llm("", org_query)]
            session['stage'] = 0
            session['non-domain'].append(search_query)
            if debug == 1: print("Non-domain--->")
                    
                
        #track no response queries
        if search_result['response_status']==0 and noresp_stage < 1:
            no_resp_list.append(search_query)
            with fileHandler(no_resp, 'w') as d: d.write(json.dumps(no_resp_list))

        ## gi learning----------------------------------------------------------------
        
    #print('search result chat',search_result['chat'],'search result strip',search_result['chat'][0].strip(),'search result of search',search_result['search'])  
    if (search_result['chat']==[] or search_result['chat'][0].strip()=='') \
    and search_result['search']=={}:
        
        search_result['search'] = {}
        search_result['filtered'] = {}
        search_result['domain'] = []
        session['stage'] = 0
            
        if len(search_terms) == 0:
            search_result['chat'] = [random.choice(ai_response["invalid_input"])]
            if debug == 1: print("Invalid Input--->", search_terms)
            
            
        
        if search_query.lower().strip() in ["exit", "cancel", "bye"]:
            if debug == 1:print("exit fallback>>>>")
            search_result['chat'] = [random.choice(ai_response["touchbase"])]
    


    #personal note - unexpected user input on themseleves
    if search_result['chat']==[]:
        checkq=search_query.lower().split()  
        if len(checkq)==3:
            if checkq[0]=='i' and checkq[1]=='am' and 'VB' in poslist[2][1]:
                search_result['chat'] = [random.choice(ai_response["noted"])]
                if debug == 1: print("Personal Input--->")
                return search_result
    
    
    
    
    outlist=[]
    for resp in search_result['chat']:
        resp = resp.replace("\n","<br>")
        resp = resp.replace("<br>"," <br> ");#added for issues with html tags need to test if it affects others bots
        wlist = resp.split(); #print(wlist)
        for w in wlist:
            nw=""
            if "http:" in w.lower() or \
            "https:" in w.lower() or \
            "www." in w.lower():
                nw = "<br><a href=" + w + " target='_blank'>" + w + "</a><br>"; #print(w)
            if nw!="":
                resp = resp.replace(w, nw)
        outlist.append(resp)
    search_result['chat']=outlist


    if search_result["search"]!={}:
        if search_result['options']!=[]:
            search_result["chat"]=["Found some relevant documents, please check."]
            search_result["options"]=[]
            search_result["meta_data"]["control_id"]=""

    #Case correction
    if search_result['chat']!=[]:
        try:
            s=search_result['chat'][0][0]
            r=search_result['chat'][0][1:]
            search_result['chat']= [s.upper()+r]
        except:
            pass
    
    hist_data[len(hist_data)+1]={'user':search_query, 'bot':search_result['chat']}
    with open(hist_file,'w') as h: h.write(str(hist_data))
    if search_result['response_code'] in ['human_agent']: 
        search_result['hist_data']=hist_data
        with open(hist_file,'w') as h: h.write(str({}))
    #EXITTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
    logging(session,session_file,feedback,feedback_file); #return search_result
    #EXITTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
    
    
    #write summary data to session summary
    with open(session_path + "session_summary.txt","w") as s: 
        s.write(str(summary_to_store))
        
    #write risk data to session summary
    with open(session_path + "risk_data.txt","w") as s: 
        s.write(str(risk_data))
            
    #showing summary in search results
    if summary_to_share!="":
    
        cname = cc_data['converser_name'].strip()
        
        if search_result['search'] == {} and cname != "":
            search_result['search'][cname] = {}
        
        if cname in search_result['search']:
            search_result['search'][cname]['content'] = {}
            if response_code == 0:
                suffix = ""
            else:
                suffix = "(response code: " + str(response_code) + ")"
            search_result['search'][cname]['content']['Summary:'] = summary_to_share
            search_result['search'][cname]['page_order']=[1]
    #        search_result['search'][cname]['path'] = session_path + "session_summary.txt"
            search_result['search'][cname]['path'] = "Session Summary:" + suffix
            search_result['search'][cname]['page_score'] = [1]
    
    return search_result


##-----------------------------------------------


def logging(session,session_file,feedback,feedback_file):
    if debug == 1: print("logging")
    if debug == 1: print('stage--->',session['stage'])
    if debug == 1: print('recall--->',session['recall'])
    with fileHandler(feedback_file,"w") as s: s.write(json.dumps(feedback))
    with fileHandler(session_file,"w") as s: s.write(json.dumps(session))

							

