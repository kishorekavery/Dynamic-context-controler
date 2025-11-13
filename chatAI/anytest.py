# #import s3ops
# import os, shutil

# # fpath=os.path.dirname(os.path.abspath(__file__)) + "/training"
# # kb_path=fpath+"/kb"
# # schema_path=fpath+"/schema"

# # spath = "te/dc2_uploads/" 
# # fc = s3ops.s3_list_file(spath, 'key')
# # print(fc)
# # for fk in fc:
# #     if fk == spath: continue
# #     fn = str(fk).split('/')[-1]; print(fn)
# #     s3ops.s3_download(fk, fn)
# #     shutil.move(fn, schema_path+"/"+fn)

# spath = os.path.dirname(os.path.abspath(__file__)) +"/va_memory/"
# from ce.botops import get_session_data
# d = get_session_data(spath, "test")
# print(d)

import math
print(math.exp(-0.59))