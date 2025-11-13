print("Loading training libraries..."); print("")
import os
from ce.botops import create_index_s3
from ce.custom_schema import read_transform
from datetime import datetime
FMT = '%H:%M:%S.%f'
server_path=os.path.dirname(os.path.abspath(__file__))+"/va_memory/"
memory_path=server_path+"memory/"
from ce.path_collections import trg_log_path
#path is a local/network folder where you kept KB files to transform
path=os.path.dirname(os.path.abspath(__file__)) + "/training"
kb_path=path+"/kb"
schema_path=path+"/schema"
#schema path is a location where the transformed training files stored
#schema path will automatically generated and returned by read_transform function
#you have to manually verify schema files in case of error in training.
source="" ; # source of the training file optional customization

check=0
#if check==1:
    #    embedding = open(server_path+"/memory/"+botname+"/converse_index.txt", "r").read()
    #    embedict = ast.literal_eval(embedding)
    #    print(embedict["trg_schema_followup"])

train = 2

if train==2:
    fc = []
    for f in os.listdir(schema_path):
        fc.append(f)
       
    # if len(fc) == 0:
    #     print("No training files found at " + schema_path + \
    #           ". Please check and run command 'python training.py' again !!!")
    # elif len(fc) > 1:
    #     print("You cannot train multiple files. Train one by one with respective subject area/domain.")
    
    # else:
    botname='test'
    mode=0
    print("")
    domain = "service support"
    # domain = input("Define the subject area of training content?     : ")
    # domain = domain.strip()
    # if domain == "exit": print("Bye !!!")
    if domain == "":
        print("Response is empty. Training can't be continued.Startover again !!!" )
    else:
        file_data = open(path + "/bmi.json", "rb")
        create_index_s3(file_data, "bmi.json", "json", mode, botname, domain, server_path)
        

while train == 1:
    print("")
    today = str(datetime.today()); print(today)
    s1 = datetime.now().strftime(FMT)
    
    print("");print("")
    print("Type 'exit' to cancel the training flow at any step."); 
    print("------------------------------------------------------")
    print("Run command 'python train_bot.py' to start the training again."); 
    print("")
    
    fc = []
    for f in os.listdir(schema_path):
        fc.append(f)
    
    if len(fc) == 0:
        print("No training files found at " + schema_path + \
            ". Please check and run command 'python training.py' again !!!")
    elif len(fc) > 1:
        print("You cannot train multiple files. Train one by one with respective subject area/domain.")
        
    print("You are about to train the following files. Make sure, they are part of same bot.")
    print("")
    for f in fc: print(f)
    print("")
    files = input("Shall we proceed (Y / N)?     : ")
    files = files.strip()
    if files == "exit": print("Bye !!!"); break
    if files == "":
            print("Response is empty. Training can't be continued.Startover again !!!" )
            break
    if files.strip().lower() not in ["y","n"]:
        print("Invalid training response - "+str(files) +". Startover again !")
        break
    if files.strip().lower() == "n":
        print("Please keep the files for single bot and run command 'python training.py' again !!!")
        break

    
    print("")
    train_type = input("Training Type? (0 = New Bot, 1 = Existing Bot)     : ")
    train_type = train_type.strip()
    if train_type == "exit": print("Bye !!!"); break
    if train_type == "":
            print("Response is empty. Training can't be continued.Startover again !!!" )
            break
    train_type = int(train_type)
    if train_type not in [0, 1]:
        print("Invalid training type - " + str(train_type) +". Startover again !" )
        break
    
    botlist=[]
    for fol in os.listdir(memory_path):
        botlist.append(fol)
    
    if train_type == 1:
        if len(botlist)>0:
            print("")
            for fol in botlist: print(fol)
            print("")
            botname = input("Type the Bot Name from above list?     : ")
            botname = botname.strip()
            if botname == "exit": print("Bye !!!"); break
            if botname == "":
                print("Response is empty. Training can't be continued. Startover again !!!" )
                break
            if botname not in botlist:
                print("Invalid botname - " + str(botname) +". Startover again !!!" )
                break
        else:
            print("")
            print("There are no bots trained yet!!!. This must be your first bot.")
            train_type = 0
    
    if train_type == 0:
        print("")
        botname = input("Type new Bot Name?     : ")
        botname = botname.strip().lower()
        if botname == "exit": print("Bye !!!"); break
        if botname == "":
            print("Response is empty. Training can't be continued.Startover again !!!" )
            break
        if botname in botlist:
            print("Bot Name already exists. Please assign new name or select Existing bot. Startover again !!!")
            break

    #####
    
    if train_type == 1:
        print("")
        mode = input("Training Mode? (0 = overwrite knowledge, 1 = update knowledge)   : ")
        mode = mode.strip()
        if mode == "exit": print("Bye !!!"); break
        if mode == "":
            print("Response is empty. Training can't be continued.Startover again !!!" )
            break
        mode = int(mode)
        if mode not in [0, 1]:
            print("Invalid training mode - " + str(mode) +". Startover again !" )
            break
        
    elif train_type == 0:
        mode = 0
        print("Assigned training mode = 0 as default for New Bot training.")
        print("")
        
    #####
    
    print("")
    domain = input("Define the subject area of training content?     : ")
    domain = domain.strip()
    if domain == "exit": print("Bye !!!"); break
    if domain == "":
        print("Response is empty. Training can't be continued.Startover again !!!" )
        break
    domain = [domain]
    
    # print("")
    # transform = input("Any KB files to transform at " + kb_path + " (Y / N)?     : ")
    # if transform == "exit": print("Bye !!!"); break
    # if transform.strip().lower() not in ["y","n"]:
    #     print("Invalid training response - "+str(transform) +". Startover again !")
    #     break
    # print("")
    
    # if transform.strip().lower() == "y":
    #     read_transform(kb_path)
        
    create_index(schema_path, mode, botname, domain, server_path, source)
    
    s2 = datetime.now().strftime(FMT)
    tdelta = datetime.strptime(s2, FMT) - datetime.strptime(s1, FMT);
    
    fname = str(s1).replace(":","")
    fname = fname.replace(".","")
   
    with open(trg_log_path, "a") as lf:
        wline = today + ";" + str(train_type) + ";" + str(botname) + ";" + str(mode) + ";" + \
        str(domain) + ";" + str(transform) + ";" + str(tdelta) + "\n"
        lf.write(wline)
    
    print("");print("");print("Training Completed !!!")
    
    break