debug=1
import random, ast
from .text_preprocess import fileHandler
import json
from .fss import call_llm


def update_feedback(lsearch, feedback, feedback_type):
    den=len(lsearch)
    for doc in lsearch:
        if doc not in feedback: feedback[doc]={}
        sterm=lsearch[doc][0]
        if sterm not in feedback[doc]: feedback[doc][sterm]=0
        feedback[doc][sterm]=feedback[doc][sterm]+(feedback_type/den)
    return feedback
    

def chat_flow(session, session_path, memory_path, search_result, tag_mix, lsearch, \
              feedback, search_query, ai_response):
    print("In Staging--->", session['stage'], tag_mix) 
    reload=0; #print(session)
    if 'unanswered' in session:
        pass
    else:
        session['unanswered']=[]
    
    #basic confirmation after answered
    if session['stage']==1 and search_result['chat']==[]:
        if debug == 1: print(1.0)
        if 'accept' in tag_mix:
            if debug == 1: print(1.1)
            search_result['chat'] = [random.choice(ai_response['uat_yes'])+"<br><br>"+random.choice(ai_response['anymore'])];
            session['stage'] = 2
            session['accepted'].append(session['queries'][-1])
            feedback=update_feedback(lsearch, feedback, 1)
        
            
        elif 'reject' in tag_mix:
            if debug == 1: print(1.2)
            search_result['chat'] = [random.choice(ai_response['uat_no'])];
            session['stage'] = 0
            if len(session['queries'])>0:
                if len((session['queries']))>=2:
                    session['rejected'].append(session['queries'][-2])
                    session['unanswered'].append(session['queries'][-2])
                else:
                    session['rejected'].append(session['queries'][-1])
                    session['unanswered'].append(session['queries'][-1])
            feedback=update_feedback(lsearch, feedback, -1)
            
        else:
            if debug == 1: print(1.3)
            search_result['chat'] = [random.choice(ai_response['uat_skip'])];
            session['stage'] = 0
            session['skipped'].append(session['queries'][-1])
            reload=search_query
        
        
    #dialog closure from stage1
    if session['stage']==2 and search_result['chat']==[]:
        if debug == 1: print(2.0)
        if 'accept' in tag_mix:
            if debug == 1: print(2.1)
            search_result['chat'] = ["Sure, "+random.choice(ai_response['touchbase'])];
            session['stage'] = 0
            
        elif 'reject' in tag_mix:
            if debug == 1: print(2.2)
            search_result['chat'] = [random.choice(ai_response['bye'])];
            session['stage'] = 0
            
        else:
            if debug == 1: print(2.3)
            session['stage'] = 0
            reload=search_query
        
        
   
    #managing suggestion selection
    lastsug=ast.literal_eval(fileHandler(session_path+"last_suggestion.txt","r").read()); 
    
    if session['stage'] == 6 and search_result['chat']==[]:
        if debug == 1: print(6.0)
        learn_file=memory_path+"learning_data.txt"
        learn_dict=ast.literal_eval(fileHandler(learn_file,"r").read())
        
        if 'accept' in tag_mix:
            if debug == 1: print(6.1)
            search_result['chat'] = [lastsug['ans'][lastsug['sug']['1']]];
            search_result['response_status']=1
            session['stage'] = 0
            feedback = update_feedback(lsearch, feedback, 1)
            #learn from feedback
            que=session['queries'][-1]
            learn_dict[que]=search_result['chat'][0]
            with fileHandler(learn_file,'w') as l: l.write(json.dumps(learn_dict))
            search_result['search']={}
            session['stage'] = 0
    
        elif 'reject' in tag_mix:
            if debug == 1: print(6.2)
            lquery = session["queries"][-2]; print(lquery)
            reply = call_llm(lquery,"pk")
            search_result['chat'] = ["Ok, I found this from my general knowledge base," + reply]
            session['stage'] = 0
            feedback = update_feedback(lsearch, feedback, -1)
    
        else:
            print("options--->",search_query, lastsug['sug'])
            for k, q in lastsug['sug'].items():
                if k == search_query.strip():
                    if debug == 1: print(6.3)
                    #learn from options
                    response=lastsug['ans'][q]
                    search_result['chat']=[response]
                    search_result['response_status']=1
                    que=session['refused'][-1]
                    learn_dict[que]=response
                    with fileHandler(learn_file,'w') as l: l.write(json.dumps(learn_dict))
                    search_result['search']={}
                    session['stage'] = 0
                    break
            if search_result['chat']==[]:
                    if search_query[0] in ['1','2','3','4','5','6','7','8','9']:
                        search_result['chat']=["It's an invalid option. Please choose again."]
            session['stage'] = 0        

    print("Out Staging--->")
    return search_result, session, feedback, reload
    
