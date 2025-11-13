from .ai_textclass import ngram_map, ngram_compile,  exit_condition, sim, word_mix
#from ai_textclass import ngram_map, exit_condition, sim, word_mix

from .envar import c1_list; #print(c1_list)

#from envar import c1_list,approot

#ocrlist=open(approot+'Temp\\ocrtext\\BM1610775-1-2.txt','r').read();fdict={}
def ocr_parser(fdict,ocrtxt):    
    exitdict={}; i=0; configdict={}
    for item in c1_list:
        i=i+1
        configdict[i]=[]
        itemlist=item.split('~'); #print(itemlist)
        for f in itemlist[0].split(','):
            f=f.strip()
            if f=="":continue
            configdict[i].append(f)
            exitdict[f]=[]
            for t in itemlist[1].split(','):
                t=t.strip()
                exitdict[f].append(t)
#    print(configdict)
#    print(exitdict)
#    return
    nlist=ngram_compile(ocrtxt, 5); #print(nlist)
    ocrlist=ocrtxt.split(); olen=len(ocrlist); #print(ocrlist[15:]); return
    #tgt=1; con=-1
    for config in configdict: 
#        con=con+1; 
#        if con<tgt: continue
#        if con>tgt: return fdict 
        primekey=configdict[config][0]
        if primekey not in fdict: fdict[primekey]=""
        #print(primekey); #print(fdict)
        for f in configdict[config]:
            flen=len(f.split())
            fsts=0; refsts=0
            exit_words=exitdict[f]; #print(exit_words)
            
            #if should refer from the file; config = (field ~ ref_list, ref_file)
            if 'ref_list' in exit_words:
                ref_file=exit_words[1]
                ref_list=[ref.strip() for ref in open(ref_file)]; #print('ref-->', ref_list)
                for ref in ref_list:
                    if ref in nlist:
                       fdict[primekey]=ref
                       refsts=1
                       break
            
            if refsts==0:
                y=-1; npos=0; tpos=-1
                for nt in nlist:
                    # algining term position based on ngram_map *ngram range=flen
                    if npos==flen: npos=0
                    if npos==0: tpos=tpos+1
                    npos=npos+1
                    nsim=sim(nt.lower(), f.lower())
                    #if nsim>0.7: print('check--->', f, nt); return
                    if nt[-1]==':': nsim=nsim+0.05
                    if nsim>0.85:
                        y=tpos-flen; break
                        #print('match--->', nt, ocrlist[y]); return
                        
                if y>-1:
                    limit=0
                    while True:
                        if (y)>=olen: break
                        print(ocrlist[y],y,exit_words)
                        if exit_condition(ocrlist,y,exit_words)==1:break
                        fdict[primekey]=(fdict[primekey]+" "+ocrlist[y]).strip()
                        limit=limit+1; print(limit, fdict[primekey])
                        if limit>300: 
                            fdict[primekey]=''; break
                        y=y+1
                        fsts=1
                    #print(primekey,' : ',fdict)
            if refsts==1: break
            if fsts==1: break
        if refsts==1: break
        if fsts==1: break
    
    return fdict


