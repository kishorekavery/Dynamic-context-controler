print("Loading training libraries..."); print("")
import os, shutil
from .ce.botops import create_index_s3
from .ce.custom_schema import read_transform
from datetime import datetime
FMT = '%H:%M:%S.%f'
from .ce.path_collections import trg_log_path
#from . import s3ops
from .ce.text_preprocess import fileHandler
source="s3" ; # source of the training file optional customization
mode=1

fpath=os.path.dirname(os.path.abspath(__file__))
server_path=fpath+"/va_memory/"
train_path = fpath + "/va_memory/data_input"

def train(file_key, file_name, file_format, bot_name, domain, userid):
    trg_sts=[]

    # file_data = s3ops.s3_read_file(file_key, file_format, ""); print("--->", len(file_data))
    file_path = train_path+"/"+file_name
    async_download()
    lbreak=0
    while True:
        lbreak = lbreak + 1
        if os.path.exists(file_path): 
            trg_sts.append("file download success")
            break
        # if lbreak >= 10000:
        #     trg_sts.append("download flow broken")
        #     return trg_sts
        #     break

    print("s3_train-->", trg_sts)
    trg_sts = trg_sts + create_index_s3(file_path, file_name, file_format, mode, bot_name, domain, server_path)
    print(trg_sts)
    # s3ops.s3_delete_object(fk)
    return trg_sts
    
        

def async_download():
    print("async_download is on")
    try:
       # file_data = s3ops.s3_list_file("te/dc2_uploads/","key")
        for file_key in file_data:
            file_name = file_key.split("/")[-1]
            file_path = train_path+"/"+file_name
           # s3ops.s3_download(file_key, file_path)
            #s3ops.s3_delete_object(file_key)
    except Exception as ae:
        print(str(ae))
        ct = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
        #s3ops.s3_write_file(str(ae),"te/dc2_errors/"+str(ct)+"_download.txt","text")
    
            