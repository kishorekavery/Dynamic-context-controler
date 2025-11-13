import os

cpath=os.path.dirname(os.path.abspath(__file__))+"/"

cleanup_folders = [
    cpath + "chatAI/ce/doc_search/rag/data/processed_docs/",
    cpath + "chatAI/ce/doc_search/rag/data/unprocessed_docs/",
    cpath + "chatAI/ce/doc_search/rag/index/",
    cpath + "chatAI/ce/doc_search/rag/index/index2/",
    cpath + "chatAI/ce/doc_search/rag/index/index3/",
    cpath + "chatAI/ce/doc_search/rag/index/index4/",
    cpath + "chatAI/ce/doc_search/rag/index/index5/",
    cpath + "static/references/"
]

for fol in cleanup_folders:
    fl = os.listdir(fol)
    for f in fl:
        try:
            os.remove(fol+"/"+f)
            print(f)
        except:
            y=0