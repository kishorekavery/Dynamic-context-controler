import os, ast
from .use import get_embeddings
from .text_preprocess import fileHandler
import json


def delete_schema(query, cc_data, memory_path):
    response = ""; options = []
    query = query.strip().lower()
    
    if query == "":
        t = "Please give me a valid response."
        response = [t]
        return response, cc_data, options
   
    default_status = {'delete_level':0}
    
    delete_path = memory_path+"/"+"delete_data.txt"
    
    if not os.path.exists(delete_path):
       with open(delete_path,"w") as b:b.write(str(default_status))
    delete_data = ast.literal_eval(open(delete_path,"r").read())
    
    converse_map = {}
    converse_index = memory_path+"/"+"converse_index.json"
    if os.path.exists(converse_index):
        converse_map = json.loads(fileHandler(converse_index, "r").read())
    

    if delete_data['delete_level']==0:
        response = ["Please select the schema to delete."
                    "<br>Note: "
                    "<br>Your schema will be completely deleted along with intents."
                    "<br>You can delete only one schema at a time"]
        options=[s for s in converse_map] 
        cc_data['control_id']="s"
        delete_data['delete_level'] = 1
        with open(delete_path,"w") as b:b.write(str(delete_data))
        return response, cc_data, options
    
    if delete_data['delete_level']==1:
        if query in converse_map:
            converser_name = query
            converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
            if os.path.exists(converse_path):
                os.remove(converse_path)
            del converse_map[converser_name]
            with open(converse_index,"w") as c:c.write(json.dumps(converse_map))
            response = ["Schema " + converser_name + " has been deleted succesfully."]
            delete_data['delete_level'] = 0
            with open(delete_path,"w") as b:b.write(str(delete_data))
            cc_data['stage']=0
            return response, cc_data, options
        else:
            response = ["Prompt again for 'delete schema' and please select valid schema to delete."]
            delete_data['delete_level'] = 0
            with open(delete_path,"w") as b:b.write(str(delete_data))
            return response, cc_data, options
    
    return response, cc_data, options




def schema_rule_validations(step, label, query, converse_data, cc_data, followup):
    response = ""; options=[]; flag=0; status=0
    
    if followup != (0,""):
        flag = followup[0]
        label = followup[1]
            
    
    if query.strip()=="":
        response = "Empty Input !!!"
        
        
    if label == "bot_query":
        converse_data[step][label]=query
        response = "Query updated successfully!"
        status=1
        
        
    if label == "param_type":
        if flag==0:
            response = "What type of answer you are expecting from the user?"
            options=['Text', 'multi_choice', 'single_choice', 'Number', 'Date', 'Path', 'ID', 'Yes_or_No', 'MM-YYYY', 'Email_ID', 'Mobile_No']
            cc_data['control_id']="s"
            followup = (1, label)
            
        if flag==1:
            if query in ['multi_choice', 'single_choice']:
                converse_data[step]["info_type"] = "option_list"
                response = "Type the expected values with semi-colon (;) separated." +\
                            "Ex: option1; option2; option3"
                followup = (1.1, label)
            
            elif query in ["yes_or_no"]:
                converse_data[step]["info_type"] = "option_list"
                response = """yes_or_no type responses has additional configurations.<br>
                Please configure alternate values for yes or no as follows with semi-colon(;)...<br><br>
                Yes = value to be considered, if user response is 'yes';<br>
                No = value to be considered, if user response is 'no'<br><br>
                You can also set yes or no values to 'ignore' if you want to skip this step."""
                options=['Yes','No'] 
                cc_data['control_id']="s"
                followup = (1.2, label)
                
            else:
                converse_data[step]["info_type"] = "free_text"
                response = """The type of response you have configured will 
                allow open inputs from user with minimum validations.
                Shall we proceed?"""
                options=['Yes','No'] 
                cc_data['control_id']="s"
                followup = (1.3, label)
                
        
        
    #status = 0 ; flow is incomplete
    #status = 1; flow is complete
    return response, options, converse_data, cc_data, followup, status

    

    
# modify --------------------------------------------------------------------
def modify_schema(query, cc_data, memory_path):
    response = ""; options = []; reloaded=0
    query = query.strip().lower()
   
    default_status = {'modify_level':0, 'converser_name':"", 
                      "step":"", "label":"", "followup":(0,"")}
    
    modify_path = memory_path+"/"+"modify_data.txt"
    converse_folder = memory_path+"/"+"converse_data"+"/"
    
    if not os.path.exists(modify_path):
       with open(modify_path,"w") as b:b.write(str(default_status))
    modify_data = ast.literal_eval(open(modify_path,"r").read())
    
    
    # correction flow--------------------------------------------------------------#
    if modify_data['modify_level']==0:
        options=[]
        for f in os.listdir(converse_folder):
            if f[-4:] == ".txt":
                options.append(f[:-4])
        t = "Please select the schema to modify."
        response = [t]
        cc_data['control_id']="s"
        modify_data['modify_level']=1
        with open(modify_path,"w") as b:b.write(str(modify_data))
        return response, cc_data, options, reloaded
    
    
    if modify_data['modify_level']==1:
        converser_name = query
        converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
        if os.path.exists(converse_path):
            converse_data = ast.literal_eval(open(converse_path,"r").read())
            options=[]
            for s in converse_data:
                options.append(str(s) + ":" + str(converse_data[s]["bot_query"]))
            t = "Please select the step to modify."
            response = [t]
            cc_data['control_id']="s"
            modify_data['modify_level']=2
            modify_data['converser_name']=converser_name
            with open(modify_path,"w") as b:b.write(str(modify_data))
            return response, cc_data, options, reloaded
        else:
            t = "I cannot access other information while in modify schema"+\
                        "You can type 'cancel' to exit for other information."
            response = [t]
            return response, cc_data, options, reloaded
        
       
    if modify_data['modify_level']==2:
        converser_name = modify_data['converser_name']
        converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
        converse_data = ast.literal_eval(open(converse_path,"r").read())
        step = query.split(":")[0]
        options = []
        for label, value in converse_data[step].items():
            options.append(str(label) + ":" + str(value))
        t = "Please select the label to modify."
        response = [t]
        cc_data['control_id']="s"
        modify_data['modify_level']=3
        modify_data['step']=step
        with open(modify_path,"w") as b:b.write(str(modify_data))
        return response, cc_data, options, reloaded
    
    
    if modify_data['modify_level']==3:
        converser_name = modify_data['converser_name']
        step = modify_data['step']
        converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
        converse_data = ast.literal_eval(open(converse_path,"r").read())
        options = []
        t = "Existing value: <br>" + str(converse_data[converser_name][step]) + \
            "<br><br> Please modify and submit new values as per the guidelines."
        response = [t]
        modify_data['modify_level']=4
        with open(modify_path,"w") as b:b.write(str(modify_data))
        return response, cc_data, options, reloaded
    
    
    if modify_data['modify_level']==4:
        followup = modify_data["followup"]
        response, options, converse_data, cc_data, followup, status = \
            schema_rule_validations(step, label, query, converse_data, cc_data, followup)
        
        modify_data["followup"] = followup
        modify_data = ast.literal_eval(open(modify_path,"r").read())
        
        if status == 1:
            with open(converse_path,"w") as cd: cd.write(str(converse_data))
            choices = "<br><br>If you have any further changes, please select waht it is.<br>"
            response = [response + choices]
            # schema_rule_validations: response is text not list
            options.append("Modify another label in this step.")
            options.append("Modify another step in this schema.")
            options.append("Modify another schema.")
            options.append("No more changes.")
            modify_data['modify_level']=5
            with open(modify_path,"w") as b:b.write(str(modify_data))
            return response, cc_data, options, reloaded
        
    
    
    if modify_data['modify_level']==5:
        if query == "Modify another label in this step.".lower():
            modify_data['modify_level']=2
            with open(modify_path,"w") as b:b.write(str(modify_data))
            reloaded = 1
            
        if query == "Modify another step in this schema".lower():
            modify_data['modify_level']=1
            with open(modify_path,"w") as b:b.write(str(modify_data))
            reloaded = 1
            
        if query == "Modify another schema.".lower():
            modify_data['modify_level']=0
            with open(modify_path,"w") as b:b.write(str(modify_data))
            reloaded = 1
            
        if query == "No more changes.".lower():
            modify_data['modify_level']=0
            with open(modify_path,"w") as b:b.write(str(modify_data))
            cc_data["stage"]=0
            
        return response, cc_data, options, reloaded
            
    return response, cc_data, options, reloaded

    



# build-------------------------------------------------------------------------------    
def build_schema(query, cc_data, memory_path):
    response = ""; options = []; reloaded=0
    default_status = {'intents':0, 'converser_name':'', 'step':'', 'atempts':0,
                       'last_level':0, 'schema_type':'', 'build_level':1}
    
    #all validation against query is in lower case
    query = query.strip().lower(); print('query in build---> ', query)
   
    #flag negative queries
    neg=0
    neg_list = ["not ", "don't", "dont", "can't", "cant", "couldn't", "couldnt", "unable", "no "]
    for item in neg_list:
        if item in query: neg=1; break
            
    if query == "":
        t = "Please give me a valid response."
        response = [t]
        return response, cc_data, options, reloaded
    
    build_path = memory_path+"/"+"build_data.txt"
    if not os.path.exists(build_path):
       with open(build_path,"w") as b:b.write(str(default_status))
    build_data = ast.literal_eval(open(build_path,"r").read())
    
    print("build_data-----> ", build_data)
    print("build_level----> ", build_data['build_level'])
    # handling atempts ######################################################
    if build_data['atempts'] > 1:
        if build_data['last_level'] == build_data['build_level']:
            build_data['atempts'] = 0
            with open(build_path,"w") as b:b.write(str(build_data))
            t = """I found some memory issues and understood 
                that you are going in loop. Hence, I am starting overagain.
                Sorry for the inconvenience casused.<br><br>"""
            response=[t]
            with open(build_path,"w") as b:b.write(str(default_status))
            reloaded=1
            return response, cc_data, options, reloaded
        else:
            build_data['atempts'] = 0
    
    build_data['atempts'] = build_data['atempts']+1
    build_data['last_level'] = build_data['build_level']
    with open(build_path,"w") as b:b.write(str(build_data))
    #########################################################################
    
    
    converse_index = memory_path+"/"+"converse_index.json"
    if not os.path.exists(converse_index):
       with open(converse_index,"w") as b: b.write(json.dumps({}))
    converse_map = ast.literal_eval(open(converse_index,"r").read())
    
    if build_data['converser_name']!='' and build_data['step']!='':
        # assuming level 1, 2 & 3 done - this is common memory for other levels
        converser_name = build_data['converser_name']
        step = build_data['step']
        converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
        converse_data = ast.literal_eval(open(converse_path,"r").read())
        
        
    
    if build_data['build_level'] in [1, 1.1, 1.2]:
        if build_data['build_level'] == 1:
            t = "Please select the schema type."
            response=[t]
            options=['New','Existing'] 
            cc_data['control_id']="s"
            build_data['build_level'] = 1.1
            with open(build_path,"w") as b: b.write(str(build_data))
            return response, cc_data, options, reloaded
        
        if build_data['build_level'] == 1.1:
            if query == 'new':
                build_data['schema_type'] = 'new'
                with open(build_path,"w") as b: b.write(str(build_data))
                build_data['build_level'] = 1.2
                with open(build_path,"w") as b: b.write(str(build_data))
                reloaded=1
                return response, cc_data, options, reloaded
            elif query == 'existing':
                build_data['schema_type'] = 'existing'
                with open(build_path,"w") as b: b.write(str(build_data))
                t = "Please select the schema to edit."
                response=[t]
                options=[s for s in converse_map.keys()] 
                cc_data['control_id']="s"
                build_data['build_level'] = 2
                with open(build_path,"w") as b: b.write(str(build_data))
                return response, cc_data, options, reloaded
            else:
                build_data['build_level'] = 1
                with open(build_path,"w") as b: b.write(str(build_data))
                reloaded=1
                return response, cc_data, options, reloaded
    
        if build_data['build_level'] == 1.2:
            t = """Sure, I can help you with building new schema.
            <br> Please give a specific name to your schema. It must be a single word.
            Use '_' to join the words, if needed.
            <br> Examples: medical_diagnosis, password_reset…etc."""
            response = [t]
            build_data['build_level'] = 2
            with open(build_path,"w") as b: b.write(str(build_data))
            return response, cc_data, options, reloaded
    
    #level change ################################################################
    
    if build_data['build_level'] == 2:
        
        if build_data['schema_type'] == 'new' and query in converse_map:
            t = "Schema Name already exists. Please give a new name."
            response = [t]
            return response, cc_data, options, reloaded
            
        elif build_data['schema_type'] == 'existing' and query not in converse_map:
            if neg==1:
                build_data['build_level'] = 1
                with open(build_path,"w") as b: b.write(str(build_data))
                reloaded=1
                return response, cc_data, options, reloaded
            else:
                t = "Please select a valid schema name."
                response = [t]
                options=[s for s in converse_map.keys()] 
                cc_data['control_id']="s"
                build_data['build_level'] = 2
                with open(build_path,"w") as b: b.write(str(build_data))
                return response, cc_data, options, reloaded
        else:
            query = query.replace(" ","_")
            build_data['converser_name']=query
            with open(build_path,"w") as b: b.write(str(build_data))
            
            t = """Type five or more intents to invoke the """+ "<b>'"+query+"'</b>" +""" schema. 
            <br><br>Make sure to use semmi-colon (;) to separate them.<br><br>
            Ex: For "password_reset" , type... "I want to reset my password"; 
            "I forgot my password"…etc."""
            response = [t]
            build_data['build_level'] = 3
            with open(build_path,"w") as b: b.write(str(build_data))
            return response, cc_data, options, reloaded
    
    #level change ################################################################
    
    if build_data['build_level'] == 3:
        #this is the stage repeated to add new steps
        if build_data['intents']==0:
            invoke_list = query.split(";")
            
            if len(invoke_list)<5:
                t="""Need minimum of five intents. 
                Also, please check if you have used semmi-colon (;) to separate them."""
                response = [t]
                return response, cc_data, options, reloaded
            else:
                converser_name = build_data['converser_name']
                converse_map[converser_name]=(invoke_list,get_embeddings(invoke_list).tolist(), 'primary')
                with open(converse_index,"w") as cfile: cfile.write(str(converse_map))
                build_data['intents']=1
                with open(build_path,"w") as b: b.write(str(build_data))
        
        if build_data['converser_name']!='':
            # if this condition not met, we need to reset the memory
            converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
            if not os.path.exists(converse_path):
                with open(converse_path,"w") as b:b.write(str({}))
            converse_data = ast.literal_eval(open(converse_path,"r").read())
            
            clen = len(converse_data)+1
            step = "step"+str(clen); #step will get added here
            build_data['step']=step
            with open(build_path,"w") as b: b.write(str(build_data))
            
            converse_data[step] = {}
            converse_data[step]["bot_query"] = ""
            converse_data[step]["param_type"] = ""
            converse_data[step]["expected_values"] = []
#            converse_data[step]["summary_text"] = ""
            converse_data[step]["value_to_yes"] = ""
            converse_data[step]["value_to_no"] = ""
#            converse_data[step]["transfer_to_yes"] = ""
#            converse_data[step]["transfer_to_no"] = ""
#            converse_data[step]["check_point"] = ""
            converse_data[step]["check_point_input"] = ""
            converse_data[step]["check_point_response"] = ""
#            converse_data[step]["fulfilment_type"] = ""
#            converse_data[step]["fulfilment_api"] = ""
#            converse_data[step]["fulfilment_input"] = ""
#            converse_data[step]["calculation"] = ""
#            converse_data[step]["gender"] = ""
            converse_data[step]["closure_msg"] = ""
            
            with open(converse_path,"w") as cd: cd.write(str(converse_data))
            
            t = "Let's configure the conversation " + step + "." + \
            """<br>At the end of the step, you will be asked to 'Add' more steps or 'Close' the schema.
            <br><br> Type the query that bot should ask to user."""
            response=[t]
            build_data['build_level'] = 4
            with open(build_path,"w") as b: b.write(str(build_data))
            return response, cc_data, options, reloaded
        
        else:
            with open(build_path,"w") as b: b.write(str(default_status))
            reloaded=1
            return response, cc_data, options, reloaded
        
    #level change ################################################################
                
    if build_data['build_level'] == 4:
        converse_data[step]["bot_query"] = query
        with open(converse_path,"w") as cd: cd.write(str(converse_data))
        
        t = "What type of answer you are expecting from the user for the query:" + "'"+query+"'?"
        response=[t]
        options=['Text', 'multi_choice', 'single_choice', 'Number', 'Date', 'Path', 'ID', 'Yes_or_No', 'MM-YYYY', 'Email_ID', 'Mobile_No']
        cc_data['control_id']="s"
        build_data['build_level'] = 5
        with open(build_path,"w") as b: b.write(str(build_data))
        return response, cc_data, options, reloaded
    
    #level change ################################################################
        
    if build_data['build_level'] == 5:  
        converse_data[step]["param_type"] = query
        with open(converse_path,"w") as cd: cd.write(str(converse_data))
        
        if query in ['multi_choice', 'single_choice']:
            converse_data[step]["info_type"] = "option_list"
            t = "Type the expected values with semi-colon (;) separated." +\
            "Ex: option1; option2; option3"
            response=[t]
            build_data['build_level'] = 5.1
            with open(build_path,"w") as b: b.write(str(build_data))
        elif query in ["yes_or_no"]:
            converse_data[step]["info_type"] = "option_list"
            t = """yes_or_no type responses has additional configurations.<br>
            Please configure alternate values for yes or no as follows with semi-colon(;)...<br><br>
            Yes = value to be considered, if user response is 'yes';<br>
            No = value to be considered, if user response is 'no'<br><br>
            You can also set yes or no values to 'ignore' if you want to skip this step."""
            response=[t]
            options=['Yes','No'] 
            cc_data['control_id']="s"
            build_data['build_level'] = 5.2
            with open(build_path,"w") as b: b.write(str(build_data))
        else:
            converse_data[step]["info_type"] = "free_text"
            t = """The type of response you have configured will 
            allow open inputs from user with minimum validations.
            Shall we proceed?"""
            response=[t]
            options=['Yes','No'] 
            cc_data['control_id']="s"
            build_data['build_level'] = 5.3
            with open(build_path,"w") as b: b.write(str(build_data))
        return response, cc_data, options, reloaded
        
    #level change ################################################################
        
    if build_data['build_level'] in [5.1, 5.2, 5.3]:
        
        t = """Would you like to validate this step with 
                any previous step responses from user?<br><br>
                Ex: If you configured any previous question as Yes/No response, 
                you can validate user response to execute this step.
                <br> Previous question: Have you travlled recently?
                <br> Current question: Where did you travel?
                <br> Scenario: If asnwer for 'previous question' is 'Yes' 
                it is meaningful to execute 'current question'. 
                Else, bot will skip to next step in the conversation."""
        
        if build_data['build_level'] == 5.1:
            option_list = query.split(";")
    
            if len(option_list)>1:
                converse_data[step]["expected_values"] = option_list
                with open(converse_path,"w") as cd: cd.write(str(converse_data))            
                response=[t]
                options=['Yes','No']
                cc_data['control_id']="s"
                build_data['build_level'] = 6
                with open(build_path,"w") as b: b.write(str(build_data))
            else:
                alt_t="""Need minimum of two options. Also, 
                    please check if you have used semmi-colon (;) to separate them."""
                response = [alt_t]
            
            
        if build_data['build_level'] == 5.2:
            try:
                resp_list = query.split(";")
                yval = resp_list[0].split("=")[1].strip().lower()
                nval = resp_list[1].split("=")[1].strip().lower()
                if yval != "ignore":
                    converse_data[step]["value_to_yes"]=yval
                if nval != "ignore":
                    converse_data[step]["value_to_no"]=nval
                with open(converse_path,"w") as cd: cd.write(str(converse_data))
            except:
                z=0
                
            response=[t]
            options=['Yes','No']
            cc_data['control_id']="s"
            build_data['build_level'] = 6
            with open(build_path,"w") as b: b.write(str(build_data))
            
        if build_data['build_level'] == 5.3:
            if query == "yes":
                response=[t]
                options=['Yes','No']
                cc_data['control_id']="s"
                build_data['build_level'] = 6
                with open(build_path,"w") as b: b.write(str(build_data))
        return response, cc_data, options, reloaded
    
    #level change ################################################################    
        
    if build_data['build_level'] == 6:
        if query == 'yes':
            converse_data[step]["check_point"]="parameter"
            for s in converse_data:
                if converse_data[s]['expected_values']!=[]:
                    for val in converse_data[s]['expected_values']:
                        options.append(s + "|" +converse_data[s]["bot_query"]+ " = " + val)
            t = "Please choose the required validations to execute this step."
            response=[t]
            cc_data['control_id']="m"
            build_data['build_level'] = 7
            with open(build_path,"w") as b: b.write(str(build_data))
        else:
            t = "This step with query '"+converse_data[step]["bot_query"] + "',"+\
            """will be executed as independant step without any validations from previous steps.<br>
            Are you ok to proceed?"""
            response=[t]
            options=['Yes','No']
            cc_data['control_id']="s"
            build_data['build_level'] = 6.1
            with open(build_path,"w") as b: b.write(str(build_data))
        return response, cc_data, options, reloaded
 
    #level change ################################################################
            
    if build_data['build_level'] == 6.1:
        if query == "yes":
            build_data['build_level'] = 7
            with open(build_path,"w") as b: b.write(str(build_data))
            reloaded=1
        if query == "no":
            build_data['build_level'] = 6
            with open(build_path,"w") as b: b.write(str(build_data))
            reloaded=1
        return response, cc_data, options, reloaded
    
    #level change ################################################################    
    
    if  build_data['build_level'] == 7:
        checkpoints = query.split(",")
        if len(checkpoints) >0:
            check_input=""; check_response=""
            for check in checkpoints:
                c = check.split("=")
                check_input = check_input + c[0].strip().split("|")[0] + ";"
                check_input = check_input + c[1].strip() + ";"    
            
            converse_data[step]["check_point_input"] = check_input
            converse_data[step]["check_point_response"] = check_response
            with open(converse_path,"w") as cd: cd.write(str(converse_data))
            
        t = """You can add any 'closure notes' in this step. 
        <br><br> This is optional and can be used to close the conversation. 
        Add only if this is your final step in schema. 
        <br><br> Ex: 'Thanks for reaching me, it was nice to talk to you.'
        Else, type 'ignore'."""
        response=[t]
        build_data['build_level'] = 8
        with open(build_path,"w") as b: b.write(str(build_data))
        return response, cc_data, options, reloaded
    
    #level change ################################################################
    
    if  build_data['build_level'] == 8:
        if query != "ignore":
            converse_data[step]["closure_msg"] = query
            with open(converse_path,"w") as cd: cd.write(str(converse_data))
            
            t = "Would you like to build additional step?"
            response=[t]
            options=['Yes','No']
            cc_data['control_id']="s"
            build_data['build_level'] = 9
            with open(build_path,"w") as b: b.write(str(build_data))
        return response, cc_data, options, reloaded
    
    #level change ################################################################
            
    if  build_data['build_level'] == 9:
        if query == "yes":
            build_data['build_level'] = 3
            with open(build_path,"w") as b: b.write(str(build_data))
            reloaded=1
        if query == "no":
            t = """Alright, I have build the schema and trained it now.<br>
            You can invoke the conversation wtih the configured intents."""
            response=[t]
            build_data['build_level'] = 0
            with open(build_path,"w") as b:b.write(str(default_status))
            cc_data['stage'] = 0
        return response, cc_data, options, reloaded
    
    #level change ################################################################
        
    return response, cc_data, options, reloaded
        