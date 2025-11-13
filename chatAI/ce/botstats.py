import os, ast
from .text_preprocess import custom_preprocess, fileHandler

encoding='iso-8859-1'#assigned in few lines


def get_no_response(bot_name, server_path, userid):
    memory_path = server_path + "memory/" + userid + "/" + bot_name + "/"
    no_resp_list=[]
    if os.path.exists(memory_path):
        no_resp_list = ast.literal_eval(fileHandler(memory_path + 'no_response.txt', 'r').read())
    not_answered = [q for q in set(no_resp_list)]
    return not_answered


def clear_no_response(query, bot_name, server_path, userid):
    memory_path = server_path + "memory/" + userid + "/" + bot_name + "/"
    no_resp_list=[]
    if os.path.exists(memory_path):
        no_resp_list = ast.literal_eval(fileHandler(memory_path + 'no_response.txt', 'r').read())
        print("In clear-->", no_resp_list)
        if query in no_resp_list:
            no_resp_list.remove(query)
        elif len(no_resp_list)==1 and no_resp_list[0]==query:
            no_resp_list=[]
    with fileHandler(memory_path + 'no_response.txt', 'w') as m: m.write(str(no_resp_list))
    return no_resp_list


def bot_stats(server_path, userid):
    memory_path = server_path + "memory/" + userid + "/"
    bot_data={}
    for bot in os.listdir(memory_path):
        bot_data[bot]={}
        
        s=0; l=0;ul=0; no_resp_list=[]; learnings=[]
        if os.path.exists(memory_path + bot + "/sessions"):
            for session in os.listdir(memory_path + bot + "/sessions"):
                #print("session"+session)
                s=s+1;
                sessions = ast.literal_eval(fileHandler(memory_path+bot+ '/sessions/'+session+'/session_data.txt', 'r').read())
                answered = sessions['answered']
                l = l+len(answered)
                try:
                    unanswered = sessions['unanswered']
                except:
                    unanswered=[]
                ul = ul+len(unanswered)
                    
            no_resp_list = ast.literal_eval(fileHandler(memory_path + "/" + bot + '/no_response.txt', 'r').read())
            learnings = ast.literal_eval(fileHandler(memory_path + "/" + bot + '/learning_data.txt', 'r').read())
            
        bot_data[bot]["sessions"] = s
        bot_data[bot]["answered"] = l
        bot_data[bot]["unanswered"] = ul
        bot_data[bot]["no_responses"] = len(no_resp_list)
        bot_data[bot]["learnings"] = len(learnings)
        print("botname======>",bot)
        log_retention = ast.literal_eval(fileHandler(memory_path + "/" + bot + '/config/misc.txt', 'r').read())
#        print(log_retention)
        bot_data[bot]["log_retention"] = log_retention['log_retention']
        try:
            docs = ast.literal_eval(fileHandler(memory_path + "/" + bot + '/doc_index.json', 'r').read())
        except:
            docs = ast.literal_eval(open(memory_path + "/" + bot + '/doc_index.json', 'r',encoding="utf-8").read())
        bot_data[bot]["documents"] = len(docs)

        faq = ast.literal_eval(fileHandler(memory_path + "/" + bot + '/domain_data.json', 'r').read())
        f=0
        for domain, qna in faq.items(): f=f+len(qna)
        bot_data[bot]["faq"] = f

    return bot_data


def stats_check(query, bot_name, server_path, userid):
    stats=0; 
    if type(query)==str:
        query=query.lower()
        if "#not answered" in query:
            stats=get_no_response(bot_name, server_path, userid)
        elif "#summary" in query:
            stats=bot_stats(server_path, userid)
    return stats