import os
path=os.getcwd()
from .ocr_core import ocr_extract
from .ocr_preprocess import create_images
from .ai_textclass import extract_path
from PIL import Image as PilImage
from PyPDF2 import PdfFileWriter, PdfFileReader
#from ai_textclass import defined_split

def read_input(inputfile):
    text_seq=''
    if inputfile.endswith('.txt'): 
        for line in open(inputfile,'r'):
            text_seq=text_seq+line+" "; #print(line)
    if inputfile[:-4].lower() in ['.jpg','.png','.pdf','.tif']:
         text_seq=read_ocr(inputfile)
    return text_seq


def read_ocr(inputfile):
    ocrtext=""
    dirc, file = extract_path(inputfile)
    create_images(dirc, file)
    for f in os.listdir(dirc+"/"+"temp"):
        image_path=dirc+"/"+"temp"+"/"+f
        ocrtext=ocrtext+" "+ocr_extract(img_path)
        os.remove(image_path)
    return ocrtext