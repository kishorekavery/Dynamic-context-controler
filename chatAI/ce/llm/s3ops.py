# import boto3
# import sys
# import os
# import pandas as pd
# import io
# from io import StringIO
# import json
# import matplotlib.pyplot as plt
# import matplotlib.image as mpimg
# import numpy as np
# from regex import F


# s3_te_url = "https://cogxtadata.s3.us-east-2.amazonaws.com/te"

# te_fols = ['accounts', 'archive', 'authQ', 'config', 'courses', 'datasets', 'issues', 'libs', 'logs',
#            'pages', 'pipelines', 'plots', 'pycode', 'SQL', 'uploads', 'workspaces']



# s3_resource = boto3.resource('s3',
#                     aws_access_key_id= 'AKIAYUM23SMD34NUAFHA',
#                     aws_secret_access_key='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')

# s3_client = boto3.client('s3',
#                     aws_access_key_id= 'AKIAYUM23SMD34NUAFHA',
#                     aws_secret_access_key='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')

# s3_bucket_name='cogxtadata'


# def s3_object_exist(file_key):
#     try:
#         s3_resource.Object(s3_bucket_name, file_key).load()
#         return True
#     except:
#         return False


# def s3_download(file_key, local_folder):
#     # bucket = s3_resource.Bucket(s3_bucket_name)
#     s3_client.download_file(s3_bucket_name, file_key, local_folder)
    


# def s3_get_last_modified(file_key):
#     bucket = s3_resource.Bucket(s3_bucket_name)
#     object = bucket.Object(file_key)
#     return object.last_modified



# def s3_read_image(file_key):
#     bucket = s3_resource.Bucket(s3_bucket_name)
#     object = bucket.Object(file_key)
#     file_stream = io.StringIO()
#     object.download_fileobj(file_stream)
#     img = mpimg.imread(file_stream)
#     return img



# def s3_write_image(data, file_key):
#     obj = s3_resource.Object(s3_bucket_name, file_key)
#     result = obj.put(Body=data)




# def s3_list_file(folder_prefix, return_data):
#     file_list = []
#     my_bucket = s3_resource.Bucket(s3_bucket_name)
#     for file in my_bucket.objects.filter(Prefix=folder_prefix):
#         if return_data == "name":
#             file_list.append(file.key.split("/")[-1])
#             file_list = [f for f in sorted(file_list)]
#         elif return_data == "key":
#             file_list.append(file.key)
#     return file_list



# def s3_read_file(file_key, data_type, delim):
#     obj = s3_resource.Object(s3_bucket_name, file_key)
#     data = obj.get()['Body'].read()

#     if data_type == "text":
#         str_data = data.decode('utf8').replace("'", '"')
#         return str_data

#     if data_type == "json":
#         str_data = data.decode('utf8').replace("'", '"')
#         json_obj = json.loads(str_data)
#         return json_obj

#     if data_type == "df":
#         df = pd.read_csv(io.BytesIO(data), header=0, delimiter=delim, low_memory=False)
#         return df
    
#     else:
#         return s3_read_image(file_key)



# def s3_rename_object(cur_key, new_key, d_type):
#     fdata = s3_read_file(cur_key, d_type, "")
#     s3_write_file(fdata, new_key, d_type)
#     s3_delete_object(cur_key)



# def s3_write_file(data, file_key, data_type):
#     if data_type == "text":
#         data = str(data)
#         obj = s3_resource.Object(s3_bucket_name, file_key)
#         result = obj.put(Body=data)

#     if data_type == "json":
#         data = json.dumps(data)
#         obj = s3_resource.Object(s3_bucket_name, file_key)
#         result = obj.put(Body=data)

#     if data_type == "df":
#         csv_buffer = StringIO()
#         data.to_csv(csv_buffer)
#         s3_resource.Object(s3_bucket_name, file_key).put(Body=csv_buffer.getvalue())

#     else:
#         s3_write_image(data, file_key)



# def s3_simple_read(file_key):
#     obj = s3_resource.Object(s3_bucket_name, file_key)
#     data = obj.get()['Body'].read()
#     return data


# def s3_simple_write(data, file_key):
#     data = str(data)
#     obj = s3_resource.Object(s3_bucket_name, file_key)
#     result = obj.put(Body=data)


# def s3_append_textdata(new_data, file_key, delim):
#     if not s3_object_exist(file_key):
#         s3_write_file(new_data, file_key, "text")
#     else:
#         old_data = s3_read_file(file_key, "text", "")
#         cur_dat = old_data + delim + new_data
#         s3_write_file(cur_dat, file_key, "text")



# def s3_remove_textdata(input_value, file_key):
#     fi = s3_read_file(file_key,"text","")
#     fi = fi.replace(input_value,"")
#     s3_write_file(fi,file_key,"text")



# def s3_delete_object(file_key):
#     obj = s3_resource.Object(s3_bucket_name, file_key)
#     obj.delete()



# def s3_make_public(file_key):
#     object_acl = s3_resource.ObjectAcl(s3_bucket_name, file_key)
#     response = object_acl.put(ACL='public-read')



# def s3_create_folder(folder_key):
#     if folder_key[-1] !="/":
#         folder_key = folder_key+"/"
#     obj = s3_resource.Object(s3_bucket_name, folder_key)
#     result = obj.put(Body='')



# def s3_copy_file(src_file_key, des_file_key,data_type):
#     src_data = s3_read_file(src_file_key,data_type,"")
#     s3_write_file(src_data,des_file_key,data_type)



# def s3_copy_folder(src_folder_key,des_folder_key, file_ext):
#     src_files = s3_list_file(src_folder_key,"name")
#     if file_ext in [".txt", ".csv", ".tsv"]: data_type = "text"
#     if file_ext == ".json": data_type = "json"
#     extlen = len(file_ext)
#     for f in src_files:
#         try:
#             if f[-extlen:] == file_ext or file_ext == "all":
#                 s3_copy_file(src_folder_key+"/"+f, des_folder_key+"/"+f, data_type)
#                 print(f, " ---->copied")
#         except:
#             print(f, " ---->failed")



# ##-----------------------------admin functions-------------------##

# public_folders = ['datasets','libs','plots','pycode','uploads','workspaces']

# auto_public = ['plots', 'uploads', 'workspace']

# manage_folders = ['archive','logs','plots','workplaces']


# def s3_manage_workspace(folder_key):
#     plot_keys = s3_list_file(folder_key, "key")
#     for key in plot_keys:
#         if key[-4:] == ".png":
#             s3_delete_object(key)


# def s3_delete_by_prefix(folder_key, prefix):
#     plot_keys = s3_list_file(folder_key, "name")
#     for key in plot_keys:
#         print(key)
#         if key[:len(prefix)] == prefix:
#             print("deleted")
#             s3_delete_object(folder_key+"/"+key)


# def s3_manage_plots():
#     plot_files = s3_list_file("te/plots","name")
#     for pf in plot_files:
#         f_plot = pf[:-4]
#         p_key = "te/plots/"+pf

#         f_part = pf.split("_")[:-1]; #print(f_part)
#         f_root = ""
#         for fp in f_part:
#             f_root = f_root+fp+"_"
#         f_root = f_root.strip("_"); #print(f_root)
#         f_key = "te/pages/"+f_root+".html_src.txt"

#         if s3_object_exist(f_key):
#             pf_data = s3_read_file(f_key,"text","")
#             #pf_data = pf_data.replace("https://cogxta.com/te/plots/", s3_te_url+"/plots/")
#             #s3_write_file(pf_data,f_key,"text")
#             # print(f_key); print(pf_data); break
#             if f_plot not in pf_data:
#                 s3_delete_object(p_key)
#                 print("Not in use: ", p_key)
#             else:
#                 print("In Use: ", p_key)
#         else:
#             s3_delete_object(p_key)
#             print("Not found: ", p_key)
#     s3_folder_public("te/plots")




# def s3_folder_public(folder_prefix):
#     file_keys = s3_list_file(folder_prefix, "key")
#     for file_key in file_keys:
#         s3_make_public(file_key)
#         print(file_key)


# def s3_default_public():
#     s3_folder_public("resources")
#     for fol in public_folders:
#         folder_prefix = "te/"+fol
#         s3_folder_public(folder_prefix)



# def s3_copy_pages():
#     print(len(s3_list_file("te/courses","key")))
#     pg = s3_list_file("te/courses","key")
#     for k in pg:
#         s3_delete_object(k)
#     s3_copy_folder("te/pages","te/courses",".txt")
#     print(len(s3_list_file("te/courses","key")))


# def s3_view_issues():
#     ilist = s3_list_file("te/issues", "key")
#     rdict = {}
#     for k in ilist:
#         fdata = s3_read_file(k, "text", "").split("\n")
#         fname = k.split("/")[-1]
#         rdict[fname] = {}
#         for issue in fdata:
#             if issue.strip()=="": continue
#             kv = issue.split("||")
#             rdict[fname][kv[0]]=kv[1]
#     for r,v in rdict.items(): print(r, " : ", v)
#     return rdict

# #-----------------------------------------------------------------------

