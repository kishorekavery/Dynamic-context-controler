from numpy import dot
import numpy as np
import os
from sentence_transformers import SentenceTransformer, util
import torch

model = SentenceTransformer('paraphrase-MiniLM-L6-v2')


def cos_matrix_multi(matrix, vector):
    if matrix.shape == (0,): return [0]
    dotted = np.dot(matrix,vector)
    matrix_norms = np.linalg.norm(matrix, axis=1)
    vector_norm = np.linalg.norm(vector)
    matrix_vector_norms = np.multiply(matrix_norms, vector_norm)
    neighbors = np.divide(dotted, matrix_vector_norms)
    coslist = [sim[0] for sim in neighbors]
    return coslist


def cos_score(collection, query):
    cos_scores = util.pytorch_cos_sim(collection, query)[0]
    return cos_scores

def get_top_k(cos_scores, top_k):
    top_results = cos_scores.argsort(descending=True)[:top_k]
    return top_results


def vec_sim(a,b):
    a = np.array(a); b=np.array(b)
    result = dot(a,b)
    return result


def get_embeddings(sentence):
    # Get sentence embeddings
    embeddings = model.encode(sentence)
    # embeddings_np = embeddings.detach().numpy()
    return embeddings


# data = ["Ticket type", "Car Rental","Rental cars may be used but alternative transport"]; #print(data)
# new_query = "Which type of car is allowed for rental"
# qa = open("../training/schema/mlqa.csv","r").read().split("\n")
# data = [item.split(",")[0] for item in qa if item.split(",")[0].strip()!=""]; print(data[:10])
# mat = get_embeddings(data);
# print(mat) 
# vec = get_embeddings([new_query]); print(vec)

# s=time.time()
# for emb in mat:
#    print(vec_sim(emb, vec.T))
# e=time.time(); print(e-s)
# print("")
# s=time.time()
# print(cos_matrix_multi(mat,vec.T))
# e=time.time(); print(e-s)
#
