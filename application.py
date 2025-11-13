from collections import Counter
import collections
from flask import Flask, request, render_template,jsonify
from flask_cors import CORS, cross_origin
import re
from datetime import datetime
import os, json, ast
import numpy as np

from chatAI.ce.chat import search
from chatAI.ce.botops import delete_bot, create_index_s3
from chatAI.ce.text_preprocess import fileHandler
# from chatAI import s3ops
# from chatAI import s3_train
from chatAI.ce import fss 
from chatAI.ce.botops import get_bots, get_session_data
import gc
import requests
import math, random
from chatAI.ce.use import get_embeddings, vec_sim
from sklearn.metrics.pairwise import cosine_similarity
# from chatAI.ff_data.ff_index import image_index,pdf_index,video_index,display_video,display_3d_model,model_index
from chatAI.ce.ai_textclass import sort_by_value

cpath=os.path.dirname(os.path.abspath(__file__))
# print(defect_index)
    
mail_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
FMT = '%H:%M:%S.%f'
YMD = "%Y%m%d"

application = Flask(__name__)
CORS(application)


@application.route('/')
def root():
    return render_template('index.html')


@application.route('/api')
def api():
    return render_template('api.html')


@application.route('/reset')
def pwreset():
    return render_template('reset.html')


@application.route('/admin')
def admin():
    return render_template('admin.html')


cur_dir = os.path.dirname(os.path.abspath(__file__))
services_dir =  cur_dir + "/chatAI/"
server_path = services_dir + "va_memory/"
# print("server_path: " + server_path)

path_data = {
    "server_path" : server_path,
    "static_dir" : cur_dir + "/static/"
}



doclist = {};domainlist = {}
stopwords={}; synset={}; ai_response={}; bot_control={}; embed_map={}; qembed_data={};
gi_tags={}; conv_data={}; context_map={}; closed_converse={}; taxonomy={}; cc_tags={}

encoding='iso-8859-1'
def refreshMemory(bot):
    user_bot_path = server_path+"memory"
    # bot_collections = ["test"]

    # if userid!="":
    #     user_bot_path = server_path+"memory/"+userid
    #     bot_collections = [bot for bot in os.listdir(user_bot_path)]

    # print("bot collections--->", bot_collections)
    # for bot in bot_collections:
    if bot !="":
        memory_path = user_bot_path+"/"+bot+"/"
        # if not os.path.isdir(memory_path): continue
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




@application.route('/ai/status', methods = ['GET'])
@cross_origin(origin='*')
def status():
    return "Cogxta DC2 service is running..."



def similarity_score(vector1, vector2):
    vector1 = np.array(vector1).reshape(1, -1)
    vector2 = np.array(vector2).reshape(1, -1)
    similarity_matrix = cosine_similarity(vector1, vector2)
    similarity = similarity_matrix[0, 0]
    return similarity



#-------------------------------------------------------------------


@application.route('/ai/signup', methods = ['POST'])
@cross_origin(origin='*')
def signup():
    response={}
    req = request.json; print("API input--------------->", req)
    sname = req["signup_name"].strip()
    smobile = req["signup_mobile"].strip()
    smail = req["signup_mail"].strip()
    sorg = req["signup_org"].strip()
    spwd = req["signup_pwd"]
    srpwd = req["signup_repwd"]
    # scode = req["auth_code"]
    # interest = req["interest"]
    # topics = req["topics"]
    # requirement = req["requirement"]


    if smail=="":
        response["status"]=500
        response["message"]="Mail ID cannot be empty !!!"
    elif sname == "":
        response["status"] = 500
        response["message"] = "Name cannot be empty !!!"
    elif spwd == "":
        response["status"] = 500
        response["message"] = "Password cannot be empty !!!"
    elif spwd != srpwd:
        response["status"] = 500
        response["message"] = "Retype password not matched !!!"
    elif not (re.fullmatch(mail_pattern, smail)):
        response["status"] = 500
        response["message"] = "Invalid mail format !!!"
    else:

        # auth, response = manage_auth(smail, scode)
        # if auth == 0:
        #     print(response)
        #     return response

        try:
            now = datetime.now()
            st = now.strftime(YMD)

            login_info = {"password": spwd, "access_level": 0}
            
            account_path = server_path+"accounts/"+smail+".json"
            with open(account_path, "w") as lfile:
                lfile.write(json.dumps(login_info))

            response["status"] = 200
            response["message"] = "Welcome to Cogxta!!!"
                        
        except Exception as err:
            response["status"] = 500
            response["message"] = err

    print("response------>", response)
    return response






@application.route('/ai/signin', methods = ['POST'])
@cross_origin(origin='*')
def signin():
    response={}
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
        account_path = server_path+"accounts/"+smail+".json"
        try:
            if os.path.exists(account_path):

                udata = json.loads(open(account_path,"r").read())

                if udata["password"]==spwd:
                    response["status"] = 200
                    response["message"] = "Signin successful !!!"
                else:
                    response["status"] = 500
                    response["message"] = "Incorrect password !!!"
            else:
                response["status"] = 500
                response["message"] = "User does not exist in our system !!!. Please signup."

        except Exception as err:

            response["status"] = 500
            response["message"] = err

    print("response------>", response)
    return response





@application.route('/ai/reset', methods = ['POST'])
@cross_origin(origin='*')
def reset():
    response={}
    req = request.json; print("API input--------------->", req)
    smail = req["reset_mail"].strip()
    spwd = req["reset_pwd"]
    srpwd = req["reset_repwd"]


    if smail=="":
        response["status"]=500
        response["message"]="Mail ID cannot be empty !!!"
    elif spwd == "":
        response["status"] = 500
        response["message"] = "Password cannot be empty !!!"
    elif spwd != srpwd:
        response["status"] = 500
        response["message"] = "Retype password not matched !!!"
    elif not (re.fullmatch(mail_pattern, smail)):
        response["status"] = 500
        response["message"] = "Invalid mail format !!!"
    else:

        # auth, response = manage_auth(smail, scode)
        # if auth == 0:
        #     print(response)
        #     return response

        try:
            now = datetime.now()
            st = now.strftime(YMD)

            account_path = server_path+"accounts/"+smail+".json"
            rbac = json.loads(open(account_path,"r").read())
            rbac["password"] = spwd
            with open(account_path, "w") as lfile:
                lfile.write(json.dumps(rbac))
            response["status"] = 200
            response["message"] = "Password Reset done"
                        
            #unified_log(smail, 'signup', response["message"], "signin")

        except Exception as err:
            #unified_log(smail, 'signup', "Error:"+str(err), "signin")

            response["status"] = 500

    print("response------>", response)
    return response




@application.route('/ai/chat', methods = ['POST'])
@cross_origin(origin='*')
def chat():
    response = {}
    status = 1
    try:
        req = request.json
        print(req)
        query = req['query']
        userid = req['userid']
        bot_name = req['bot_name']
        sessionid = req['sessionid']
        gender = req['gender']
        sources = req['sources'].split("|")
        api_handler_id = req['api_handler_id']
        # sources = [s for s in sources if s.strip()!=""]
        sources = ['Trained Schema', 'Q&A', 'Documents', 'Defects']
        # print("Sources>>>>", sources); #['Trained Schema', 'Q&A', 'Documents', 'Defects']


        doclist, domainlist, qembed_data, embed_map, stopwords, synset, ai_response, bot_control, gi_tags, context_map = refreshMemory(bot_name)
    
        config={"stopwords":stopwords[bot_name], "synset":synset[bot_name], 
                "ai_response":ai_response[bot_name], "bot_control":bot_control[bot_name],  
                "gi_tags":gi_tags[bot_name],
                "context_map":context_map[bot_name]}                

        resValues = search(query, userid, bot_name, sessionid, gender, doclist[bot_name], 
                        domainlist[bot_name], config, path_data,embed_map[bot_name], qembed_data[bot_name], sources,api_handler_id)
        
        print(resValues)

        #custom image display
        defect_index = json.loads(open(cpath+"/data.json","r").read())
        qw = set(query.lower().split()); print("qw-->", qw)
        qlen = len(qw)
        if resValues['api_handler_id'] != 1:
            if 'Defects' in sources and resValues["meta_data"] == {} or resValues['meta_data']['converser_name'] == '':
                query_embedding = get_embeddings(query); #print(query_embeding)

                for defect_data in defect_index:
                    kw = set(defect_data["keywords"].lower().split()); #print(qw, kw)
                    klen = len(kw)
                    match=0
                    cowords = kw.intersection(qw); #print("cowords-->", cowords)
                    match_len = len(cowords)
                    if klen>0 and match_len>=2 and match_len/qlen>0.5:
                        match=1
                        print("defect image----->", kw, defect_data["defectfile"])
                    # else:
                    #     kw_embeding = get_embeddings(kw)
                    #     vsim = similarity_score(query_embeding, kw_embeding); #print(kw, vsim)
                    #     if vsim>0.7:
                    #         match=1
                    if match==1:
                        try:
                            chat = '<br><h5><img src="static/images/guide.png" width="20px" height="20px" /><u>Defectbook Results:</h5></u><h6><strong>Cause:</strong><br> '+str(defect_data['cause'])+'</h6><br><h6><strong>Action:</strong> <br>'+str(defect_data['action'])+'</h6>'
                            resValues['chat'].append('<div style="border: solid 1px #999999; border-radius:10px; background-color:inherit; padding:20px 20px; box-shadow: 5px 10px #999999;">'+chat+'</div>')
                            
                            resValues['mr_data']['defect_cause']=defect_data['cause']
                            resValues['mr_data']['defect_action']=defect_data['action']
                            if defect_data["defectfile"].strip()!="":
                                img_str = "<br><h5><img src='static/images/troubleshooting.png' width='20px' height='20px' /> <u>DefectBook Image reference:</u></h5>" + \
            "<img src='static/defects/" + defect_data["defectfile"] + "'/>" + \
        "<p class='m-0'><img src='static/images/comment.png' width='20px' height='20px' /> <button type='button' class='btn btn-outline-primary addcomment' data-imgid='" + \
            defect_data["defectfile"] + "'>Add Comments</button></p>"

                                img_div = '<div style="border: solid 1px #999999; border-radius:10px; background-color:inherit; padding:20px 20px; box-shadow: 5px 10px #999999;">'+img_str+'</div>'
                                resValues['chat'].append(img_div)
                                
                                resValues['mr_data']['defect_image']=defect_data['defectfile']
                            if "comments" in defect_data:
                                comment_data = "<h5><u>Previous Comments:</u></h5><ol>"
                                for comnt in defect_data["comments"]:
                                    comment_data = comment_data + "<li>"+comnt.strip()+"</li>"
                                    
                                comment_data = comment_data+"</ol>"
                                
                                resValues['chat'].append('<div style="border: solid 1px #999999; border-radius:10px; background-color:inherit; padding:20px 20px; box-shadow: 5px 10px #999999;">'+comment_data+'</div>')
                                resValues['mr_data']['defect_comments'] = defect_data['comments']
                        except:
                            y=0
                        break

            #image index
            image_index = json.loads(open(cpath+"/static/references/image_ref/image_data.json","r").read())
            video_index = json.loads(open(cpath+"/static/references/video_ref/video_data.json","r").read())

            if image_index != {}:
                for image_data in image_index:
                    print("image -->",image_data)
                    kw = set(image_data["keywords"].lower().split())
                    klen = len(kw)
                    match = 0
                    cowords = kw.intersection(qw)
                    match_len = len(cowords)
                    if klen > 0 and match_len >= 2 and match_len / qlen > 0.5:
                        match = 1
                        print("key_image----->", kw, image_data["image"])

                    if match == 1:
                        try: 
                            if image_data['image'].strip()!="":
                                image_append = f"<h5><b> Image Reference:</b></h5><br><img src='static/references/image_ref/{image_data['image']}' >"
                                resValues['chat'].append('<div style="border: solid 1px #999999; border-radius:10px; background-color:inherit; padding:20px 20px; box-shadow: 5px 10px #999999;max-width: 700px;max-height: 1000px;">'+image_append+'</div>')
                                resValues['mr_data']['reference_image'] = image_data['image']
                        except:
                            y=0
                        break
            
            #Video index
            if video_index != {}:
                for video_data in video_index:
                    print("video -->", video_data)
                    kw = set(video_data["keywords"].lower().split())
                    klen = len(kw)
                    match = 0
                    cowords = kw.intersection(qw)
                    match_len = len(cowords)
                    if klen > 0 and match_len >= 2 and match_len / qlen > 0.5:
                        match = 1
                        print("key_video----->", kw, video_data["video"])

                    if match == 1:
                        try:
                            if video_data['video'].strip() != "":
                                video_append = f"<h5><b> Video Reference:</b></h5><br><video width='480' height='640' controls><source src='static/references/video_ref/{video_data['video']}'type='video/mp4'></video>"
                                resValues['chat'].append('<div style="border: solid 1px #999999; border-radius:10px; background-color:inherit; padding:20px 20px; box-shadow: 5px 10px #999999;max-width: 700px;max-height: 1000px;">' + video_append + '</div>')
                                resValues['mr_data']['reference_video'] = video_data['video']
                        except:
                            pass
                        break
        else:
            resValues['chat'].append("")
                #--------------------------------------------------------------
            
    # Aatral's code starts

    # # Custom 3D model display
    #     max_similarity_3dmodel = 0
    #     max_sim_model = None

    # # Find the most similar model to the query
    #     for model_name, model_path in model_index.items():
    #         model_embedding = get_embeddings(model_name)
    #         similarity_model = vec_sim(query_embedding, model_embedding.T)
    
    #         if similarity_model > max_similarity_3dmodel:
    #             max_similarity_3dmodel = similarity_model
    #             max_sim_model = model_name

    # # Display the most similar model if similarity is above a threshold
    #         if max_similarity_3dmodel > 40 and max_sim_model is not None:
    #             resValues['chat'].append(display_3d_model(model_index[max_sim_model]))
    #             print(max_similarity_3dmodel)
    #             print('in 3d model')
    #             resValues['chat'].append('<br>')

    #     # Your code for comparing and displaying videos
    #     max_similarity_video = 0
    #     max_video_name = None

    #     for video_name, video_path in video_index.items():
    #         video_embedding = get_embeddings(video_name)  # Assuming you have a function to get embeddings
    #         similarity = vec_sim(query_embedding, video_embedding.T)
    #         print(video_name, similarity)
    
    #         if similarity > max_similarity_video:
    #             max_similarity_video = similarity
    #             max_video_name = video_name

    #         print('this is the vector similarity value', similarity, max_similarity_video)

    #     if max_similarity_video > 40:
    #         resValues['chat'].append(display_video(video_index[max_video_name]))



    #     #pdf display with icon
    #     max_similarity_pdf = 0
    #     max_pdf_name = None

    #     for pdf_name, pdf_info in pdf_index.items():
    #         pdf_embedding = get_embeddings(pdf_name)
    #         similarity_pdf = vec_sim(query_embedding, pdf_embedding.T)
            
    #         if similarity_pdf > max_similarity_pdf:
    #             max_similarity_pdf = similarity_pdf
    #             max_pdf_name = pdf_name

            
    #     if max_similarity_pdf > 40:
    #         #pdf_link = f"<div style='position:relative'><a href='{pdf_index[max_pdf_name]['url']}' target='_blank'></div><div><img src='{pdf_index[max_pdf_name]['icon']}' alt='PDF Icon' width='35' height='35' style='position:absolute; bottom:20; right:20'></a><embed src='{pdf_index[max_pdf_name]['url']}' width='800px' height='1000px' /></div>"
    #         pdf_link = f"<div style='position:relative'><a href='{pdf_index[max_pdf_name]['url']}' target='_blank'></div><div><embed src='{pdf_index[max_pdf_name]['url']}' width='800px' height='1000px' /></div>"
    #         resValues['chat'].append(pdf_link)
    #         resValues['chat'].append('<br>')

    #Aatral's Code end


        # if resValues['search'] != {}:
        #     #doc_url = 'https://cogxtadata.s3.us-east-2.amazonaws.com/te/dc2_docs/'
        #     doc_url = 'te/dc2_docs/'
        #     sdata=["<br>Document results for your reference:<br>"]
        #     for f, data in resValues['search'].items():
        #         fdata = "<br><a href='" + doc_url+f +"' target='_blank' style='color:blue;'>"+f+"</a><br>"
        #         i=0; cdata=""
        #         for p, c in data['content'].items():
        #             cdata = cdata + "(pg:"+p+") "+c+"...<br>"
        #         sdata.append("<p>"+fdata+cdata+"</p><br>")
                    
        #     resValues['chat'] = resValues['chat']+sdata
        #     resValues['search'] = {}
        print("json_data------>",resValues['mr_data'])
        print('response---->',resValues)
        response['ai_response'] = resValues; #print(response)
        

    except Exception as ae:
        status=500
        err_msg = " Error: "+str(ae)
        print(err_msg)
        response['error'] = err_msg

    response['ai_status'] = status
    response=json.dumps(response)
    return response




@application.route('/ai/upload', methods=['POST'])
@cross_origin(origin='*')
def upload():
    response = {}
    trg_sts = []
    print(request)
    print(request.form)
    try:
        file = request.files['filename']
        bot_name = request.form['botname']
        domain = request.form['description']
        userid = request.form['userid']

        bot_name = bot_name.strip().lower()

        file_name = file.filename
        file_data = file.read()
        file_size = len(file_data)
        file_format = file_name.split(".")[-1]
        # print('domain---->'+domain)
        
        unique_id = f"Image_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        unique_id_vid = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        if file_format.lower() in ["jpg", "png"]:
            keywords = domain

            unique_filename = f"{unique_id}.{file_format}"
            file_dir = os.path.join(cpath, 'static', 'references', 'image_ref')
            os.makedirs(file_dir, exist_ok=True)
            
            file_path = os.path.join(file_dir, unique_filename)
            file.seek(0)  # Reset file pointer to the beginning
            file.save(file_path)

            print('---->keyword', keywords)

            json_data = {
                'image': unique_filename,
                'keywords': keywords
            }

            json_file_path = os.path.join(file_dir, 'image_data.json')

            # Read existing data, if any
            if os.path.exists(json_file_path):
                with open(json_file_path, 'r') as json_file:
                    try:
                        existing_data = json.load(json_file)
                    except json.JSONDecodeError:
                        existing_data = []
                print(f"Existing data loaded: {existing_data}")
            

            # Append new data
            existing_data.append(json_data)

            # Write updated data back to the file
            with open(json_file_path, 'w') as json_file:
                json.dump(existing_data, json_file, indent=4)
                print(f"JSON data saved to {json_file_path}")
            
            response['status'] = 200
            response['message'] = f"Successfully uploaded | received file: {file_name}, size: {file_size}"
            return jsonify(response)
        
        elif file_format.lower() in ["mp4", "avi", "mov"]:
            # Handling video files
            keywords = domain
            unique_filename = f"{unique_id_vid}.{file_format}"
            file_dir = os.path.join(cpath, 'static', 'references', 'video_ref')
            
            os.makedirs(file_dir, exist_ok=True)
            file_path = os.path.join(file_dir, unique_filename)
            file.seek(0)
            file.save(file_path)

            print('---->keyword', keywords)

            json_data = {
                'video': unique_filename,
                'keywords': keywords
            }

            json_file_path = os.path.join(file_dir, 'video_data.json')

            # Read existing data, if any
            if os.path.exists(json_file_path):
                with open(json_file_path, 'r') as json_file:
                    try:
                        existing_data = json.load(json_file)
                    except json.JSONDecodeError:
                        existing_data = []
                print(f"Existing data loaded: {existing_data}")

            # Append new data
            existing_data.append(json_data)

            # Write updated data back to the file
            with open(json_file_path, 'w') as json_file:
                json.dump(existing_data, json_file, indent=4)
                print(f"JSON data saved to {json_file_path}")

            response['status'] = 200
            response['message'] = f"Successfully uploaded video | received file: {file_name}, size: {file_size}"
            return jsonify(response)
        else:
            if file_format == "pdf":
                doc_key = f"te/dc2_docs/{file_name}"
                with open(os.path.join(cpath, "static", "references", file_name), 'wb') as f:
                    f.write(file_data)
                # s3ops.s3_write_file(file_data, doc_key, file_format)
                # s3ops.s3_make_public(doc_key)
            
            else:
                file_data = file_data.decode("utf-8")
                
            print("before:", trg_sts)
            trg_sts += create_index_s3(file, file_name, file_format, 1, bot_name, domain, server_path, userid)
            trg_sts.append(f"file size: {file_size}")
            print("After:", trg_sts)
            
            # refreshMemory(userid, bot_name)
            refreshMemory(bot_name)
            
            print("file saved--->", file_name)
            response['status'] = 200
            response['message'] = str(trg_sts)
            return jsonify(response)

    except Exception as ae:
        err_msg = f" Error: {str(ae)}"
        print(err_msg)
        response['status'] = 500
        response['message'] = f"{err_msg} | received file: {file_name}, size: {file_size}"
        return jsonify(response)




@application.route('/ai/bots', methods=['POST'])
@cross_origin(origin='*')
def bots():
    try:
        req = request.json
        userid = req['userid']; print("get bots of--->", userid)

        bot_stats = []
        
        # if userid in ["arun101185@gmail.com","connect@cogxta.com"]:
        #     for usr in os.listdir(server_path + "memory/"):
        #         if usr == "test": continue
        #         print("getting for user---->", usr)
        #         bots = get_bots(server_path, usr); print("bots--->", bots)
        #         for bot in bots:
        #             stat = get_session_data(server_path, bot, usr)
        #             bot_stats.append([bot, usr+"<hr>"+stat])

        # else:
        bots = get_bots(server_path, userid); print("bots--->", bots)
        for bot in bots:
            stat = get_session_data(server_path, bot, userid)
            bot_stats.append([bot, stat])
        return bot_stats
       
    except Exception as ae:
        err_msg = " Error: " + str(ae)
        # unified_log("lab_user", f_name, err_msg, "upload")
        return err_msg + " For support mail to connect@cogxta.com"


@application.route('/ai/deletebot', methods=['POST'])
@cross_origin(origin='*')
def deletebot():
    try:
        req = request.json
        botname = req['botname']
        userid = req['userid']
        response = delete_bot(botname, server_path, userid)
        return response
       
    except Exception as ae:
        err_msg = {"Error": str(ae) + " For support mail to connect@cogxta.com"}
        # unified_log("lab_user", f_name, err_msg, "upload")
        return err_msg



@application.route('/ai/stats', methods=['POST'])
@cross_origin(origin='*')
def stats():
    try:
        req = request.json
        bot_name = req['bot_name']; print(bot_name)
        userid = req['userid']
        return get_session_data(server_path, bot_name, userid)
       
    except Exception as ae:
        err_msg = " Error: " + str(ae)
        # unified_log("lab_user", f_name, err_msg, "upload")
        return err_msg + " For support mail to connect@cogxta.com"
    

@application.route('/defectbook')
def defectbook():
    return render_template('defectbook.html')

# @application.route('/adddefect')
# def adddefect():
#     return render_template('adddefect.html')

# @application.route('/alldefect')
# def alldefect():
#     return render_template('alldefect.html')


@application.route('/api/getdata')
def get_data():
    with open('data.json', 'r') as file:
       return json.load(file)

@application.route('/api/chartdata')
def chartdata():
    jsondata = json.loads(open(cpath+"/data.json","r").read())
    # print(defect_index)
    name_counts = Counter(item['sparename'] for item in jsondata)
    keys = list(name_counts.keys())
    values = list(name_counts.values())
    
    date_counts = Counter((datetime.strptime(item['dateoccured'], "%d/%m/%Y")).strftime("%b") for item in jsondata)
    keys1 = list(date_counts.keys())
    values1 = list(date_counts.values())

    defect_count = collections.Counter(item['defect'] for item in jsondata)
    defect_count = sort_by_value(defect_count)
    defects = dict(defect_count)
    defects = dict(list(defects.items())[:3])
    keys2 = list(defects.keys())
    values2 = list(defects.values())

    avg_recovery_time = 10

    chart = {
        'piechart': {'x': keys, 'y': values},
        'barchart': {'x': keys1, 'y': values1},
        'defects': {'x': keys2, 'y': values2},
        'avg_recovery_time': avg_recovery_time,
    }

    return chart
    

@application.route('/api/postdefect', methods = ['POST'])
@cross_origin(origin='*')
def reg():
    response={}

    sourcefile = request.files.get('defectfile')

    if sourcefile:
        with open('temp.json', 'r') as file:
           data = json.load(file)
        data['defectimg_count'] = data['defectimg_count'] + 1
        with open('temp.json', 'w') as file:
           json.dump(data, file, indent=4)
        filecount = str(data['defectimg_count'])
        req_filename = sourcefile.filename
        fName, ext = os.path.splitext(req_filename)
        filename = fName+'_'+filecount+ext
        sourcefile.save('./static/defects/' + filename)
    else:
        filename = ''
    
    # print(file)
    jsondata = {
        "dateoccured": request.form['dateoccured'],
        "defect": request.form['defect'],
        "cause": request.form['cause'],
        "action": request.form['action'],
        "undertaken": request.form['undertaken'],
        "dartno": request.form['dartno'],
        "spareid": request.form['spareid'],
        "sparename": request.form['sparename'],
        "sparesused": request.form['sparesused'],
        "tokeninhanddate": request.form['tokeninhanddate'],
        "completedon": request.form['completedon'],
        "remarks": request.form['remarks'],
        "defectfile": filename,
        "keywords": request.form['keywords']
    }
    req = jsondata; 
    # print("API input--------------->", req)
    json_file = "data.json"
   
    try:
        with open('data.json', 'r') as json_file:
            existing_data = json.load(json_file)

            # Check if existing_data is a list
        if isinstance(existing_data, list):
            # Append new form submission to existing data
            existing_data.append(req)
        else:
            # If existing_data is not a list, create a new list with the existing data and the new form submission
            existing_data = [existing_data, req]


        # Write updated JSON data back to file
        with open('data.json', 'w') as json_file:
            json.dump(existing_data, json_file, indent=4)

        response["status"] = 200
        response["message"] = "Data saved successful !!!"

    except Exception as err:
        #unified_log(smail, 'signin', "Error:"+str(err), "signin")
        response["message"] = err
        response["status"] = 500
   
    print("response------>", response)
    return response


@application.route('/api/resratings', methods=['POST'])
@cross_origin(origin='*')
def resratings():
    try:
        req = request.json
        flag = req['flag']; 
        # print(flag)
        return req
       
    except Exception as ae:
        err_msg = " Error: " + str(ae)
        # unified_log("lab_user", f_name, err_msg, "upload")
        return err_msg + " For support mail to connect@cogxta.com"
    

@application.route('/api/addcomment', methods=['POST'])
@cross_origin(origin='*')
def addcomment():
    response={}
    try:
        req = request.json
        comment = req['comments']; 
        imgid = req['imgid']; 
        # print('hi')
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
            for row in data:
                if row['defectfile'] == imgid:
                    if 'comments' in row:
                        row['comments'].append(comment)
                    else:
                        row['comments'] = [comment]
        with open('data.json', 'w') as json_file:
           json.dump(data, json_file, indent=4)

        response['message'] = 'success'
        # req = request.json
        # comment = req['comments']; 
        # imgid = req['imgid']; 
        # # print(flag)
        # response['message'] = imgid
        return response
       
    except Exception as ae:
        err_msg = " Error: " + str(ae)
        # unified_log("lab_user", f_name, err_msg, "upload")
        return err_msg + " For support mail to connect@cogxta.com"
    

print("DC2 application is running...")
if __name__ == "__main__":
    application.debug = True
    application.run('localhost',port=5002, threaded=True)
