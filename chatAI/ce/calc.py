from .ai_textclass import sim, ngram_compile
from .text_preprocess import text_normalizer

import numpy as np
def cos_sim(a, b):
	dot_product = np.dot(a, b)
	norm_a = np.linalg.norm(a)
	norm_b = np.linalg.norm(b)
	return dot_product / (norm_a * norm_b)

#cos_sim([1,2,3],[3,9,1])


def get_pos_diff(poslist):
    posdiff=0
    if poslist!=[]: 
        if len(poslist)==1: 
            posdiff=0
        else:
            difflist=[]; i=len(poslist)-1
            while True:
                if i-1<0: break
                difflist.append(poslist[i]-poslist[i-1])
                i=i-1
            posdiff=(sum(difflist)/len(difflist))
    return posdiff


def get_proxymity(posdiff,occurance,search_len):
    inverse_pd = 1/posdiff
    avg_pd = inverse_pd/occurance
    proxymity = avg_pd/search_len
    return proxymity


def get_score(proxymity,occurance,search_len):
    match = 1+(occurance/search_len)
    proxy = 1+proxymity
    score = (match*0.999)+(proxy*0.001)
    return score

def struct_sim(a,b):
    alist = ngram_compile(a,2)
    blist = ngram_compile(b,2)
    netlen = (len(alist)+len(blist))/2
    if netlen == 0: return 0
    match = 0
    for x in alist:
        fchr = x[0]
        xlen = len(x.split())
        xl = len(x)
        for y in blist:
            if fchr!=y[0]:continue
            if xlen!=len(y.split()): continue
            if abs(xl-len(y))>2: continue
            if sim(x,y)>=0.8:
                match = match+1
    ssim = match/netlen
    return ssim


def check_relevance(ix, compare,last_sim, synset, gi_tags, stopwords,voc_list,similarity_thres):
    response=0;
    queryx, termx, normx, xlen = text_normalizer(compare, synset, gi_tags, stopwords, voc_list)
    tx = [x for x in set(termx)]
    if len(termx)>0:
        #print("values -->", compare, x, ix)
        cur_sim = sim(ix, tx); #print(ix, tx, cur_sim)
        if cur_sim > last_sim and cur_sim >similarity_thres:
            last_sim = cur_sim; #print(input_terms, tt, cur_sim)
            response = 1
    return response, last_sim