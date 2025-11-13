# from numpy import dot
# import numpy as np
# import os
# from sentence_transformers import SentenceTransformer, util
# import torch
# import json
# import pandas as pd

# sentence_model = SentenceTransformer('paraphrase-MiniLM-L6-v2')
# cpath = os.path.dirname(os.path.abspath(__file__)); print(cpath)
# index_folder = cpath+"/rag/index"

# def cos_matrix_multi(matrix, vector):
#     if matrix.shape == (0,): return [0]
#     dotted = np.dot(matrix,vector)
#     matrix_norms = np.linalg.norm(matrix, axis=1)
#     vector_norm = np.linalg.norm(vector)
#     matrix_vector_norms = np.multiply(matrix_norms, vector_norm)
#     neighbors = np.divide(dotted, matrix_vector_norms)
#     coslist = [sim for sim in neighbors]
#     return coslist

# # def cos_score(collection, query):
# #     cos_scores = util.pytorch_cos_sim(collection, query)[0]
# #     return cos_scores

# # def get_top_k(cos_scores, top_k):
# #     top_results = cos_scores.argsort(descending=True)[:top_k]
# #     return top_results

# # def search_context(query):
# #     q_embed = sentence_model.encode(query)

# #     with open(index_folder + '/index1.json', "r") as file:
# #             index1 = json.load(file)

# #     with open(index_folder + '/index3.json', "r") as file:
# #             index3_m = json.load(file)
# #     print("loaded")
# #     doc_pg = list(index3_m.keys())
# #     pg_emb = np.array(list(index3_m.values()))
# #     cosim = cos_matrix_multi(pg_emb, q_embed.T)
# #     top_r = cosim.index(max(cosim))
# #     source = doc_pg[top_r].split("_")
# #     docid = source[0]
# #     pg = source[1]
# #     print(top_r, source)
# #     with open(index_folder + '/index4/doc_' + docid +'.json', "r") as file: doc_index = json.load(file)
# #     context = "("+ index1[docid] + " -pg: " + pg +"top_score"+ str(top_r) +") "+ doc_index[pg]
# #     print(context)
# #     return context

# def search_context(query):
#     # Encode the query using the sentence model
#     q_embed = sentence_model.encode(query)

#     try:
#         # Load index files
#         with open(os.path.join(index_folder, 'index1.json'), "r") as file:
#             index1 = json.load(file)
#         with open(os.path.join(index_folder, 'index3.json'), "r") as file:
#             index3_m = json.load(file)
#         print("Indices loaded")
#     except:
#         return ""
#     # Extract document pages and their embeddings
#     doc_pg = list(index3_m.keys())
#     pg_emb = np.array(list(index3_m.values()))

#     # Calculate cosine similarity between the query embedding and the page embeddings
#     cosim = cos_matrix_multi(pg_emb, q_embed.T)
#     # print(f'--------------cosim:{cosim}')
#     # print('<<<<<<<<<<<<<',max(cosim)==cosim[347])

#     # Find the index of the page with the highest similarity score
#     top_r = cosim.index(max(cosim))
#     # print(f'--------------topr_r:{top_r}')

#     # Extract the document ID and page number from the top result
#     source = doc_pg[top_r].split("_")
#     docid = source[0]
#     pg = source[1]
#     # print(f"Top result: {top_r}, Source: {source}")

#     #AYUSH change start
#     with open(os.path.join(index_folder, f'index5/doc_{docid}.json'), "r") as file:
#         doc = json.load(file)

#     data = [(key, embedding) for key, embeddings in doc.items() for embedding in embeddings]
#     df = pd.DataFrame(data, columns=['Page', 'Embeddings'])
#     # df.to_csv('embeddings.csv', index=False)
#     # df = pd.read_csv( f'{index_folder}/index5/doc_{docid}.csv')
#     cosim = cos_matrix_multi(np.array(df['Embeddings'].tolist()),q_embed.T)
#     top_r = cosim.index(max(cosim))
#     pg = df.iloc[top_r]['Page']
#     print(f'-------------page:{pg}')
#     print(f'-------------doc:{index1[docid]}')
#     print(f'-------------score:{max(cosim)}')

    
#     #AYUSH change end
#     # Load the content of the top result document
#     with open(os.path.join(index_folder, f'index4/doc_{docid}.json'), "r") as file:
#         doc_index = json.load(file)

#     # Create the context string
#     context = doc_index[pg]
    
#     # print(f"Context: {context}")
    
#     # Create a DataFrame directly with the required details
#     df = pd.DataFrame({
#         "docid": [index1[docid]],
#         "cos_score": [cosim[top_r]],
#         "source": [source],
#         "page_number": [pg],
#         "content": [context]
#     })
    
#     pd.set_option('display.max_colwidth', None)
#     top_score = df.nlargest(1, 'cos_score')

#     scor = top_score['cos_score'].values[0]
#     if scor > 0.25:
#         doc = str(top_score['docid'].values[0])
#         pg = top_score['page_number'].values[0]
#         cont = str(top_score['content'].values[0])
#         docpath = "static/references"
#         documentlink = docpath + f"/{doc}"
#         doclink = "<a href='"+ docpath + "/"+doc+"#Page="+pg+"' style='color:blue; z-index:10;' target='_blank'>"+str(doc)+"</a>"
#         file_data = '<span style="color: red;">' + doclink + " - pg: " + str(pg) + " (Score: " + str(scor) + ")" + ":</span><br>"
#         page_data = cont
#         file_data_2 = {"link":documentlink,
#                        "page":str(pg),
#                        "doc_name":str(doc)}
#     else:
#         file_data = "No documents found."
#         page_data = "Insufficient or incomplete context to search."
#     return file_data, page_data ,file_data_2

# # Test the function
# # search_context(" FCTU Failure : Clock PLL not working")
# # search_context('FCTU failure: Looptest RELDA-INT-A fails')
# # search_context('visual inspection of bearing drive oil of antenna')

# #q = "what is power supply unit"
# #q= "tel me about softwate facilities"
# # q= "how to reach chennai to banglore"

# # search_context(q)
