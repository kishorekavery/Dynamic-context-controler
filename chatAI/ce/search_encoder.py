from sklearn.feature_extraction.text import HashingVectorizer
from scipy import spatial
vectorizer = HashingVectorizer(n_features=50)
data = ["what is lta", "how to claim lta"]
new_data = ["how to apply lta"]
#new_data = ["what is the process to claim lta"]

def encode(data):
    vector = vectorizer.transform(data)
    return list(vector.toarray()[0])

def vec_sim(a,b):
    result = 1 - spatial.distance.cosine(a,b)
    return result

def vec_match(new_vec, vector):
    sim_vector=[]
    a = new_vec[0]
    for b in vector:
        result = vec_sim(a,b)
        sim_vector.append(result)
    return sim_vector

def get_score(new_query, known_vec):
    new_vec = encode(new_query); print(new_vec)
    match_list = vec_match(new_vec,known_vec)
    return match_list

#nvec = encode(new_data); print("new vec"); print(nvec); print("")
#c=1
#for sent in data:
#    evec = encode([sent]); print("vec"+str(c));print(evec); print("")
#    c=c+1
#    sim = vec_sim(nvec, evec); print(sim); print("---")
