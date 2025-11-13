from flask import Flask, request, jsonify
import os, ast
import json
from ce.search_docs import update_click
from ce.chat import search
from ce.text_preprocess import fileHandler
from ce import botops
from ce import botstats
from ce.ai_nlp import remove_stopwords
from ce.ai_textclass import split_spl_chr
from ce.ai_textclass import sort_by_value
import logging
#from authentication.auth import requires_auth
from flask_cors import CORS, cross_origin
#import bot_controller

app = Flask(__name__)
cors = CORS(app, resources={r"/ai/*": {"origins": "*"}})

###--local settings--###
services_dir = os.path.dirname(os.path.abspath(__file__))+"/"
server_path = services_dir+"va_memory/"
print("server_path "+server_path)

doclist = {};domainlist = {}
stopwords={}; synset={}; ai_response={}; bot_control={}; embed_map={}
gi_tags={}; conv_data={}; context_map={}; closed_converse={}; taxonomy={}; cc_tags={}

encoding='iso-8859-1'
def refreshMemory():
    for bot in os.listdir(server_path+"memory"):
        memory_path = server_path+"memory/"+bot+"/"
        if not os.path.isdir(memory_path): continue
        print('botname---->',bot)
        doc_path=memory_path + 'doc_index.txt'
        if not os.path.exists(doc_path):
            with fileHandler(doc_path, 'w') as d: d.write(str("{}"))
        
        domain_path=memory_path + 'domain_data.txt'
        if not os.path.exists(domain_path):
            with fileHandler(domain_path, 'w') as d: d.write(str("{}"))
            
        embedmappath=memory_path + 'embed_map.txt'
        if not os.path.exists(embedmappath):
            with open(embedmappath, 'w') as d: d.write(str("{}"))
        try:
            doclist[bot] = ast.literal_eval(fileHandler(doc_path, "r").read())
        except:
            doclist[bot] = ast.literal_eval(open(doc_path, "r",encoding="utf-8").read())
        domainlist[bot]= ast.literal_eval(fileHandler(domain_path, "r").read())
        embed_map[bot] = ast.literal_eval(open(embedmappath, "r",encoding=encoding).read())
        stopwords[bot] = ast.literal_eval(fileHandler(memory_path+"config/stopwords.txt","r").read())
        synset[bot] = ast.literal_eval(fileHandler(memory_path+"config/synset.txt","r").read())
        ai_response[bot] = ast.literal_eval(fileHandler(memory_path+"config/ai_response.txt","r").read())
        bot_control[bot] = ast.literal_eval(fileHandler(memory_path+"config/control_metrics.txt","r").read())
        gi_tags[bot] = ast.literal_eval(fileHandler(memory_path+"config/gi_tags.txt","r").read())
        conv_data[bot] = ast.literal_eval(open(memory_path+"config/conversations.txt","r").read())
        context_map[bot] = ast.literal_eval(fileHandler(memory_path+"config/context_map.txt","r").read())
refreshMemory()

class cogxtaBotsAIException(Exception):
    status_code = 400
    def __init__(self, message, status_code=None, paybotops=None):
        Exception.__init__(self)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.paybotops = paybotops

    def to_dict(self):
        rv = dict(self.paybotops or ())
        rv['message'] = self.message
        return rv


@app.errorhandler(cogxtaBotsAIException)
def handle_invalid_usage(error):
    response = jsonify(error.to_dict())
    response.status_code = error.status_code
    return response

@app.route('/ai/status', methods = ['GET'])
#@requires_auth
@cross_origin(origin='*')
def status():
    return "chatAPI is working fine"


@app.route('/ai/refresh', methods = ['POST'])
#@requires_auth
def refreshConfig():
    print("Inside refreshConfig")
    refreshMemory()
    print("Leaving from refreshConfig")
    return "configuration refreshed"




@app.route('/ai/ask', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def chat():
    response = {}
    req = request.json
    status = 1
    try:
        query = req['query']
        userid = req['userid']
        bot_name = req['bot_name']
        sessionid = req['sessionid']
        gender = req['gender']
        
        config={"stopwords":stopwords[bot_name], "synset":synset[bot_name], 
                "ai_response":ai_response[bot_name], "bot_control":bot_control[bot_name],  
                "gi_tags":gi_tags[bot_name], "conv_data":conv_data[bot_name], 
                "context_map":context_map[bot_name]}                
   
        resValues = search(query, userid, bot_name, sessionid, gender, doclist[bot_name], domainlist[bot_name], config, server_path,embed_map[bot_name]);
        
        print('resValues---->',resValues)
        response['ai_response'] = resValues; #print(response)
        
    except Exception as ae:
           logging.exception(ae)
           status=500
           err_msg = ""
           if hasattr(ae, 'message'):
               err_msg = ae.message
           else:
               err_msg = str(ae)
           raise cogxtaBotsAIException(err_msg, status_code=status)
    response['ai_status'] = status
    response=json.dumps(response); 
    return response



@app.route('/ai/train', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def createindex():
    response = {}
    req = request.json
    status = 1
    dsresponse={}
    print("header--->",req)
    try:
        path = req['path']
        print("path--->",path)
        method = req['method']
        bot_name = req['bot_name']
        domainx = req['domainx']
        source = req['source']
        
        botops.create_index(path, method, bot_name, domainx, server_path, source)
        refreshMemory()
        print("After training")
        #print(doclist)
        dsresponse['trainResponse'] = 'Training completed'
    except Exception as ae:
           logging.exception(ae)
           status=500
           err_msg = ""
           if hasattr(ae, 'message'):
               err_msg = ae.message
           else:
               err_msg = str(ae)
           raise cogxtaBotsAIException(err_msg, status_code=status)
    response['ai_status'] = status
    response['ai_response'] = dsresponse
    response=json.dumps(response); 
    return response    



@app.route('/ai/click', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def click():
    response = {}
    req = request.json
    status = 1
    try:
        doc = req['document']
        sessionid = req['sessionid']
        bot_name = req['bot_name']
        update_click(doc,sessionid, bot_name, server_path)
    except Exception as ae:
           logging.exception(ae)
           status=500
           err_msg = ""
           if hasattr(ae, 'message'):
               err_msg = ae.message
           else:
               err_msg = str(ae)
           raise cogxtaBotsAIException(err_msg, status_code=status)
    response['ai_status'] = status
    response=json.dumps(response); 
    return response



@app.route('/ai/bots', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def list_bots():
    response={}
    req = request.json
#    server_path = req["server_path"]
    response['bots']=botops.get_bots(server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/documents', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def list_documents():
    response={}
    req = request.json
    bot_name = req["bot_name"]
    response['documents']=botops.get_documents(bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/domains', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def list_domains():
    response={}
    req = request.json
    bot_name = req["bot_name"]
    response['domains']=botops.get_domains(bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/restore_points', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def list_restore_points():
    response={}
    req = request.json
    bot_name = req["bot_name"]
    response['restore_points']=botops.get_restorepoints(bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/unlearn_document', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def document_unlearn():
    response = {}
    req = request.json
    name = req["doc_name"]
    bot_name = req["bot_name"]
    response['status'] = botops.unlearn_document(name, bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/unlearn_domain', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def domain_unlearn():
    response = {}
    req = request.json
    domainx = req["domain"]
    bot_name = req["bot_name"]
    response['status'] = botops.unlearn_domain(domainx, bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/restore_memory', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def memory_restore():
    response = {}
    req = request.json
    bot_name = req["bot_name"]
    restore_point = req["restore_point"]
    documents = req["documents"]
    domains = req["domains"]
    response['status'] = botops.restore_memory(bot_name, restore_point, documents, domains, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/delete_bot', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def bot_delete():
    response = {}
    req = request.json
    bot_name = req["bot_name"]
    response['status'] = botops.delete_bot(bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/get_noresponse', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def list_no_response():
    response = {}
    req = request.json
    bot_name = req["bot_name"]
    response['no_response_list'] = botstats.get_no_response(bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/clear_noresponse', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def remove_no_response():
    response = {}
    req = request.json
    query = req["query"]
    bot_name = req["bot_name"]
    response['no_response_list'] = botstats.clear_no_response(query, bot_name, server_path)
    response = json.dumps(response)
    return response



@app.route('/ai/bot_stats', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def bot_report():
    response = {}
    req = request.json
    response['bot_data'] = botstats.bot_stats(server_path)
    response = json.dumps(response)
    return response


@app.route('/ai/get_archive', methods = ['POST'])
#@requires_auth
@cross_origin(origin='*')
def list_archive():
    response={}
    req = request.json
    bot_name = req["bot_name"]
    response['documents']=botops.get_archivedocs(bot_name, server_path)
    response = json.dumps(response)
    return response



print("app is running...")
if __name__ == "__main__":
    app.run(port=6003)
