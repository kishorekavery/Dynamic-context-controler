import ast, os, json
from ce.chat import search
from ce.text_preprocess import fileHandler
from datetime import datetime

from ce.use import get_embeddings, vec_sim
#from ff_data.ff_index import image_index
from ff_data.ff_index import image_index,pdf_index,video_index

FMT = '%H:%M:%S.%f'

sessionid = "100"
gender = "male"

cur_dir = os.path.dirname(os.path.abspath(__file__))
services_dir =  cur_dir
server_path = services_dir + "/va_memory/"
# print("server_path: " + server_path)

path_data = {
    "server_path" : server_path,
    "static_dir" : cur_dir + "/static/"
}

#from cogsta_chat import botstats
#print(botstats.bot_stats(server_path))

doclist = {};domainlist = {}
stopwords={}; synset={}; ai_response={}; bot_control={}; embed_map={}; qembed_data={};
gi_tags={}; conv_data={}; context_map={}; closed_converse={}; taxonomy={}; cc_tags={}

encoding='iso-8859-1'
def refreshMemory(userid):
    user_bot_path = server_path+"memory"
    bot_collections = ["test"]

    if userid!="":
        user_bot_path = server_path+"memory/"
        bot_collections = [bot for bot in os.listdir(user_bot_path)]

    print(bot_collections)
    for bot in bot_collections:
        memory_path = user_bot_path+"/"+bot+"/"
        if not os.path.isdir(memory_path): continue
        print('botname---->',bot)
    
        doc_path=memory_path + 'doc_index.json'
        if not os.path.exists(doc_path):
            with fileHandler(doc_path, 'w') as d: d.write(json.dumps({}))
        
        domain_path=memory_path + 'domain_data.json'
        if not os.path.exists(domain_path):
            with fileHandler(domain_path, 'w') as d: d.write(json.dumps({}))
            
        embedmappath=memory_path + 'embed_map.json'
        if not os.path.exists(embedmappath):
            with open(embedmappath, 'w') as d: d.write(json.dumps({}))

        qembedmappath=memory_path + 'embed_data.json'
        if not os.path.exists(qembedmappath):
            with open(qembedmappath, 'w') as d: d.write(json.dumps({}))

     
        doclist[bot] =json.loads(fileHandler(doc_path, "r").read())
        domainlist[bot]= json.loads(fileHandler(domain_path, "r").read())
        qembed_data[bot] = json.loads(fileHandler(qembedmappath, "r").read())
        embed_map[bot] = ast.literal_eval(open(embedmappath, "r").read())
        
        stopwords[bot] = ast.literal_eval(fileHandler(memory_path+"config/stopwords.txt","r").read())
        synset[bot] = ast.literal_eval(fileHandler(memory_path+"config/synset.txt","r").read())
        ai_response[bot] = ast.literal_eval(fileHandler(memory_path+"config/ai_response.txt","r").read())
        bot_control[bot] = ast.literal_eval(fileHandler(memory_path+"config/control_metrics.txt","r").read())
        gi_tags[bot] = ast.literal_eval(fileHandler(memory_path+"config/gi_tags.txt","r").read())
        context_map[bot] = ast.literal_eval(fileHandler(memory_path+"config/context_map.txt","r").read())
        
        return doclist, domainlist, qembed_data, embed_map, stopwords, synset, ai_response, bot_control, gi_tags, context_map
# refreshMemory()


def test(query, bot_name, userid):
    doclist, domainlist, qembed_data, embed_map, stopwords, synset, ai_response, bot_control, gi_tags, context_map = refreshMemory(userid)
  
    config={"stopwords":stopwords[bot_name], "synset":synset[bot_name], 
            "ai_response":ai_response[bot_name], "bot_control":bot_control[bot_name],  
            "gi_tags":gi_tags[bot_name], 
            "context_map":context_map[bot_name]}                

        
    #print("debug status end"); return
    resValues = search(query, userid, bot_name, sessionid, gender, doclist[bot_name], 
                       domainlist[bot_name], config, path_data, embed_map[bot_name], qembed_data[bot_name], 
                       ['Trained Schema'],api_handler_id=1);    
    
    # #custom image display
    # print(image_index)
    # query_embeding = get_embeddings(query); #print(query_embeding)
    # for kw in image_index:
    #     kw_embeding = get_embeddings(kw)
    #     vsim = vec_sim(query_embeding, kw_embeding.T); print(kw, vsim)
    #     if vsim>0.6:
    #         resValues['chat'].append(image_index[kw])

    return resValues




chat=1

botname = "test"
userid = "kishore@cogxta.com"
query = ""
while chat==1:
    
    # if botname == "":
    #     print("Bot : ")
    #     botname = input("Bot Name?     : ")
        
    # if userid == "":
    #     print("Bot : ")
    #     userid = input("userid?     : ")
    
    query = input("User : ")
    if query in ["exit", "bye"]:print("bye"); break
    
    # if query == "change user":
    #     print("Bot : ")
    #     userid = input("userid?     : ")

    s1 = datetime.now().strftime(FMT)
    resp = test(query, botname, userid); print(resp)
    s2 = datetime.now().strftime(FMT)
    
    print("");print("")
    print("Bot : ")
    print("response: ", resp['chat'])
    print("options: ", resp['options'])
    print("code: ", resp['response_code'])
    print("ff_data", resp['ff_data'])
#    print("")
#    print(resp['search'])
    tdelta = datetime.strptime(s2, FMT) - datetime.strptime(s1, FMT); print(tdelta); print("")
    
