import random
from .ai_textclass import sim, list2text
from .converse import iterate_sim, flatten_text

debug=0

def tag_txt(search_query, gi_tags):
    search_list = search_query.lower().split()
    #do not normalize, just flatten text to keep stopwords 
    queryx = flatten_text(search_query)
    tag_mix=[]
    if search_list != []:
        for tag_name in gi_tags:
            for item in gi_tags[tag_name]:
                #print(item) #matching with first word only if questions and descisions
                if tag_name in ['quest2','accept','reject']:
                    if search_list[0]==item:
                        tag_mix.append(tag_name); #print(tag_mix)
                #do not normalize, just flatten text to keep stopwords
                itemx = flatten_text(item)
                score = iterate_sim(itemx, queryx)
                if score>0.9 and tag_name not in tag_mix:
                    tag_mix.append(tag_name)
                    break
    return tag_mix


def map_list(expected, derived, exact):
    sts=0; e=0
    
    for element in expected:
        if element in derived: e=e+1

    if exact==0:
        if e>0: sts=1
    if exact==1:
        if e==len(expected) and len(expected) == len(derived): sts=1 

    return sts


def validate_tags(search_result, tag_mix, session, context_map, ai_response):
    if tag_mix!=[]:
        tag_mix=[t for t in set(tag_mix)]; print('in validate tags--->', tag_mix)
        for mapx in context_map:
            if map_list(mapx['gi_tag'], tag_mix, mapx['exact_match']) == 1:
                if debug == 1: print(mapx['response_tag'])
                search_result['chat'] = [random.choice(ai_response[mapx['response_set']])];
                search_result['response_status'] = 1
                return search_result

        if map_list(['accept','reject'], tag_mix, 0) == 1 and session['stage'] in [0]:
            if debug == 1: print('invalid_input @ stage0')
            search_result['chat '] = [random.choice(ai_response["touchbase"])];
            search_result['response_status'] = 1
            return search_result
    return search_result
