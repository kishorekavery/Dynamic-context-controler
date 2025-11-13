from flask import Flask, request, jsonify
import os, json, ast
from flask_cors import CORS, cross_origin
import re
from searchOps import searchQ_match
from te.codeOps import validate_code, execute_by_action, get_userID
from ce.chat import search
from ce.text_preprocess import fileHandler
from datetime import datetime
from mailOps import send_auth, check_auth, check_filtrs
from te.manage_accounts import signin_log

try:
    import cPickle as pickle
except ImportError:
    import pickle

FMT = '%H:%M:%S.%f'
mail_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

app = Flask(__name__)
cors = CORS(app, resources={r"/ai/*": {"origins": "http://cogxta.com"}})

services_dir = os.path.dirname(os.path.abspath(__file__)) + "/"
server_path = services_dir + "va_memory/"
print("server_path " + server_path)

doclist = {};
domainlist = {}
stopwords = {};
synset = {};
ai_response = {};
bot_control = {};
embed_map = {}
gi_tags = {};
conv_data = {};
context_map = {};
closed_converse = {};
taxonomy = {};
cc_tags = {}

encoding = 'iso-8859-1'

def refreshMemory():
    for bot in os.listdir(server_path + "memory"):
        memory_path = server_path + "memory/" + bot + "/"
        if not os.path.isdir(memory_path): continue
        print('botname---->', bot)
        doc_path = memory_path + 'doc_index.txt'
        if not os.path.exists(doc_path):
            with fileHandler(doc_path, 'w') as d: d.write(str("{}"))

        domain_path = memory_path + 'domain_data.txt'
        if not os.path.exists(domain_path):
            with fileHandler(domain_path, 'w') as d: d.write(str("{}"))

        embedmappath = memory_path + 'embed_map.txt'
        if not os.path.exists(embedmappath):
            with open(embedmappath, 'w') as d: d.write(str("{}"))
        try:
            doclist[bot] = ast.literal_eval(fileHandler(doc_path, "r").read())
        except:
            doclist[bot] = ast.literal_eval(open(doc_path, "r", encoding="utf-8").read())
        domainlist[bot] = ast.literal_eval(fileHandler(domain_path, "r").read())
        embed_map[bot] = ast.literal_eval(open(embedmappath, "r", encoding=encoding).read())
        stopwords[bot] = ast.literal_eval(fileHandler(memory_path + "config/stopwords.txt", "r").read())
        synset[bot] = ast.literal_eval(fileHandler(memory_path + "config/synset.txt", "r").read())
        ai_response[bot] = ast.literal_eval(fileHandler(memory_path + "config/ai_response.txt", "r").read())
        bot_control[bot] = ast.literal_eval(fileHandler(memory_path + "config/control_metrics.txt", "r").read())
        gi_tags[bot] = ast.literal_eval(fileHandler(memory_path + "config/gi_tags.txt", "r").read())
        conv_data[bot] = ast.literal_eval(open(memory_path + "config/conversations.txt", "r").read())
        context_map[bot] = ast.literal_eval(fileHandler(memory_path + "config/context_map.txt", "r").read())

refreshMemory()

@app.route('/ai/status', methods = ['GET'])
@cross_origin(origin='*')
def status():
    return "Cogxta API is working fine"
    
    

@app.route('/ai/explore', methods = ['POST'])
@cross_origin(origin='*')
def explore():
    response={}; #print("tutesearch working")
    req = request.json; #print(req)
    uquery = req["uinput"]; #print(uquery)
    score_dict, score_sum = searchQ_match(uquery)
    i = 0;
    for k,v in score_dict.items():
        i=i+1
        response[" (" + str(i) +", "+ str(round(v/score_sum,2)) +")"] = k
    print("API response ---->", response)
    return response



@app.route('/ai/chat', methods = ['POST'])
@cross_origin(origin='*')
def chat():
    err_msg = ""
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
        status=500
        err_msg = " Error: "+str(ae)

    response['ai_status'] = status
    response=json.dumps(response); print(err_msg, response)
    return response




@app.route('/ai/code', methods = ['POST'])
@cross_origin(origin='*')
def code():
    response={}; print("API working")
    req = request.json; print("API input--------------->", req)
    code = req["code"]
    user = req["user"]
    action = req["action"]
    file_name = req["file_name"]
    topic = req["topic"]

    if user == "SignUp/SignIn" or user.strip() == "":
        response['output'] = "Please signin to create workspace and execute code !!!"
        return response

    else:
        user_ID = get_userID(user)
        work_path = "te/workspaces/" + user_ID
        progress_path = work_path + "/progress.pkl"
        log_path = work_path + "/user_log.txt"
        data_path = "../te/datasets"

        if not os.path.exists(work_path):
            os.makedirs(work_path)

        if not os.path.exists(log_path):
            with open(log_path,"w") as f: f.write("")

        if not os.path.exists(progress_path):
            pdict={}
            with open(progress_path, 'wb') as fp:
                pickle.dump(pdict, fp, protocol=pickle.HIGHEST_PROTOCOL)

    # validate code for quality and risks
    code, response, error = validate_code(code, user_ID, data_path)
    print("code--->", code)
    if error == 0:
        response = execute_by_action(action, code, file_name, topic, progress_path, work_path, data_path, log_path)
    print("cogxtaAPI response ---->", response)
    return response



@app.route('/ai/signup', methods = ['POST'])
@cross_origin(origin='*')
def signup():
    response={}; print("API working")
    req = request.json; print("API input--------------->", req)
    smail = req["signup_mail"].strip()
    spwd = req["signup_pwd"]
    srpwd = req["signup_repwd"]
    scode = req["signup_code"]

    if smail.strip() == "":
        response["status"] = 500
        response["message"] = "Mail ID cannot be empty !!!"
        return response

    auth_file = "te/authQ/" + smail + ".txt"
    account_path = "te/accounts/" + smail + ".pkl"

    signup_count = check_filtrs(smail)
    if signup_count>3:
        response["status"] = 500
        response["message"] = "We found multiple signup attempt from this mail ID. " \
                              "Please mail to connect@cogxta.com for further assistance."

    else:
        if os.path.exists(auth_file):
            response = check_auth(smail, scode); # 202 returned
        else:
            response = send_auth(smail); # 201 returned
            if os.path.exists(account_path):
                response["message"] = response["message"] + "<br>Note: Mail ID already registered with Cogxta. " \
                                     "You may proceed further, If you want to reset your password."

    if response["status"] == 202:
        if spwd == "":
            response["status"] = 500
            response["message"] = "Password cannot be empty !!!"
        elif spwd != srpwd:
            response["status"] = 500
            response["message"] = "Retype password not matched !!!"
        elif not (re.fullmatch(mail_pattern, smail)):
            response["status"] = 500
            response["message"] = "Invalid mail format !!!"
        else:
            try:
                st = datetime.now().strftime(FMT)
                sdict = {"pwd": spwd, "stime": st}

                with open(account_path, 'wb') as fp:
                    pickle.dump(sdict, fp, protocol=pickle.HIGHEST_PROTOCOL)
                os.remove(auth_file)

            except Exception as e:
                print(e)
                response["status"] = 500
                response["message"] = "Error in signup server. We will fix it soon. Please mail to connect@cogxta.com"

    print("response------>", response)
    return response



@app.route('/ai/signin', methods = ['POST'])
@cross_origin(origin='*')
def signin():
    response={}; print("API working")
    req = request.json; print("API input--------------->", req)
    smail = req["signin_mail"].strip()
    spwd = req["signin_pwd"]
    if smail=="":
        response["status"]=500
        response["message"]="Mail ID cannot be empty !!!"
    elif spwd == "":
        response["status"] = 500
        response["message"] = "Password cannot be empty !!!"
    elif not (re.fullmatch(mail_pattern, smail)):
        response["status"] = 500
        response["message"] = "Invalid mail format !!!"
    else:
        account_path = "te/accounts/"+smail+ ".pkl"
        try:
            if os.path.exists(account_path):

                with open(account_path, 'rb') as fp:
                    udata = pickle.load(fp)

                if udata["pwd"]==spwd:
                    response["status"] = 200
                    response["message"] = "Signin successful !!!"
                    signin_log(smail)
                else:
                    response["status"] = 500
                    response["message"] = "Incorrect password !!!"
            else:
                response["status"] = 500
                response["message"] = "User does not exist in our system !!!. Please signup."

        except Exception as e:
            print(e)
            response["status"] = 500
            response["message"] = "Error in signin server. We will fix it soon. Please mail to connect@cogxta.com"

    print("response------>", response)
    return response



print("app is running...")
if __name__ == "__main__":
    app.run()
