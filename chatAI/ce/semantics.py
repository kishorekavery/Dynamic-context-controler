
import random
from .ai_textclass import word_mix

nerlis=['organization','person','location','facility','GPE','date','time','money','percent']
amyes=['does','is','are']
wasyes=['were']
yes=['do','did','was']
sure=['can','could','may','will','shall','would']
yes_resp=["Yes","Yup"]
sure_resp=["Sure","Very well","Certainly", "Absolutely"]
wh=['what','where','when','who','which','why','how']
negverb=['do','did','does','may','would','was','are','were', 'will', 'wo']
negsense1=["nt","n't"]
negsense2=["not", "nothing"]
pverbs=['want','wanted','need','needed','look','looking','like','request','requested','require']
allq=['what','where','when','who','why','which','how','does','is','are','were','do','did','was','can','could','may','will','shall','would']

def generate_neglist():
    neglist=[]
    for y in negverb:
        for n in negsense1: neglist.append(y+n)
        for n in negsense2: neglist.append(y+" "+n)
    return neglist
neglist=generate_neglist()


def check_conflicts(query):
    nv=0; pv=0; conflict=0
    for neg in neglist:
        if neg in query: nv=1; break
    for p in pverbs:
        if p in query: pv=1; break
#    print('nv=',nv," ",'pv=',pv)
    if nv==1 and pv==1: conflict=1
    return conflict


def trim_faq(sent):
    temp_sent=[]; sentence_list=[]
    #for s in sent.split():print(s, word_mix(s))
    #removing spl charecters
    temp=[s for s in sent.split() if word_mix(s) in ['a','an','?a'] or s in ['?','.',"'"]]
    #print(temp)
    
    #joining broken words
    if temp!=[]:
        t=0
        while t<len(temp):
            if t+1<len(temp) and len(temp[t+1])==1 and temp[t+1] not in ['a','i','?','.',"'"]:
                temp_sent.append(temp[t]+temp[t+1])
                t=t+1
            else:
                temp_sent.append(temp[t])
            t=t+1
    #print(temp_sent)
    
    #if 'mpse' in sent and 'stand' in sent: print(temp_sent)
    if temp_sent!=[] and temp_sent[0] in allq:
        p=0; new_sentence=""; c=0
        for s in temp_sent:
            #print(new_sentence, sentence_list)
            if (s in allq and p>3) or c==len(temp_sent)-1: 
                sentence_list.append(new_sentence+" "+temp_sent[-1])
                new_sentence=""; p=0
            new_sentence=new_sentence+" "+s
            p=p+1; c=c+1
    else:
        sentence_list=[sent]
    #if 'mpse' in sent and 'stand' in sent: print(sentence_list)
    return sentence_list


def to_singular(txt):
    newtxt=""; #the last length is important -3, -2, -1
    trimlist=['ies','ed','er','s']
    exp=['yes','ss','eed','was','is','ther']
    for word in txt.split():
        sts=0
        x=''
        for e in exp:
            if word.endswith(e): sts=1; break
        if sts==0:
            for t in trimlist:
                if t == 'ing': x='e'
                if word.endswith(t): word=word[:-len(t)] + x; break
        newtxt=newtxt+word+" "
    return newtxt.strip()
    
                
def check_semantics(search_query, result, result_list):
    semantics=""; quests=0
    st=search_query.strip().split()[0]
    for sent in result_list:
        sentlist=sent.split()
        for q in wh:
            if q in sentlist: quests=1; break
        
    if result==1:
        if quests==0:
            if st=='what':
                semantics=["I am unable to describe what it is.But, ", "I found some results describing what it is. ", "I guess, these results should explain. "]
            if st=='when':
                semantics=["As of I know it's a subjective call. ", "It depends on the progress and need. "]
            if st=='where':
                semantics=["I would suggest to refer the URLs/Hyperlinks in the document(s). "]
            if st=='who':
                semantics=["I have no information on who is exactly. But, "]
            if st=='which':
                semantics=["I am unable to decide which one(s). "]
            if st=='why':
                semantics=["Unable to relate it to specific reason. But, "]
            if st=='how' or (st=='what' and ' do ' in search_query):
                semantics=["I found some procedure relevant to the query. ", "I found some related process to your query. "]
        
        y_var=random.choice(yes_resp)
        s_var=random.choice(sure_resp)
        
        if st in amyes:
            if ' i ' in search_query:
                semantics=[y_var+", you are"+". "]
            elif ' you ' in search_query:
                semantics=[y_var+", I am"+". "]
            else:
                semantics=[y_var+","]

        if st in wasyes:
            if ' i ' in search_query:
                semantics=[y_var+", you "+st+". "]
            elif ' you ' in search_query:
                semantics=[y_var+", I was"+". "]        
            else:
                semantics=[y_var+","]

        if st in yes:
            if ' i ' in search_query:
                semantics=[y_var+", you "+st+". "]
            elif ' you ' in search_query:
                semantics=[y_var+", I "+st+". "]
            else:
                semantics=[y_var+","]

        if st in sure:
            if ' i ' in search_query:
                semantics=[s_var+", you "+st+". "]
            elif ' you ' in search_query:
                semantics=[s_var+", I "+st+". "]
            else:
                semantics=[s_var+","]
    else:
        semantics=""
    return semantics


def learn_env(query):
    ask=0
    query=query.lower()
    qlist=query.split()
    if qlist[0] in ["it","that","this"] and qlist[1] in ["is","was"]:
        ask=1
    if qlist[0] in ["are","do","can"] and qlist[1] in ["you"]:
        ask=1
    return ask

    