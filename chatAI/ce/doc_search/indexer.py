# import os, shutil
# from .messages import messages
# import json
# import numpy as np
# import PyPDF2
# from transformers import pipeline
# # import fitz
# from sentence_transformers import SentenceTransformer
# # from sklearn.feature_extraction.text import TfidfVectorizer
# from nltk.corpus import stopwords
# from nltk.stem import WordNetLemmatizer
# # from nltk.tokenize import sent_tokenize
# from nltk.corpus import stopwords 
# from nltk.tokenize import word_tokenize, sent_tokenize 
# import pandas as pd
# import pytesseract
# from pdf2image import convert_from_path


# cpath = os.path.dirname(os.path.abspath(__file__))

# index_folder = cpath+'/rag/index'
# processed_folder = cpath+'/rag/data/processed_docs'
# unprocessed_folder = cpath+'/rag/data/unprocessed_docs'

# sentence_model = SentenceTransformer('all-MiniLM-L6-v2')


# def replace_unicode_chars_in_dict(dictionary):
#     processed_dict = {}
#     for key, value in dictionary.items():
#         # Split the value by newline characters
#         lines = value.split('\n')
#         # Process each line separately
#         processed_lines = ''
#         for line in lines:
#             # Replace Unicode characters with their ASCII equivalents
#             processed_line = ''.join(' ' if ord(c) >= 128 or ord(c) < 32 else c for c in line)
#             processed_lines+=processed_line + ' '
#         # Join the processed lines with newline characters, preserving indentation
#         # processed_text = '\n'.join(processed_lines)
#         processed_dict[key] = processed_lines
#     return processed_dict


# def top_n_sentences(word_freq_dict, n=30):
#     sorted_words = sorted(word_freq_dict, key=word_freq_dict.get, reverse=True)
#     return sorted_words[:n]


# def summarise_page_content(page_content):   
# # Tokenizing the text 
#     stopWords = set(stopwords.words("english")) 
#     words = word_tokenize(page_content) 
    
#     # Creating a frequency table to keep the  
#     # score of each word 
    
#     freqTable = dict() 
#     for word in words: 
#         word = word.lower() 
#         if word in stopWords: 
#             continue
#         if word in freqTable: 
#             freqTable[word] += 1
#         else: 
#             freqTable[word] = 1
    
#     # Creating a dictionary to keep the score 
#     # of each sentence 
#     sentences = sent_tokenize(page_content) 
#     sentenceValue = dict() 
    
#     for sentence in sentences: 
#         for word, freq in freqTable.items(): 
#             if word in sentence.lower(): 
#                 if sentence in sentenceValue: 
#                     sentenceValue[sentence] += freq 
#                 else: 
#                     sentenceValue[sentence] = freq 
    
#     sumValues = 0
#     for sentence in sentenceValue: 
#         sumValues += sentenceValue[sentence] 
   
#         # Average value of a sentence from the original text 
        
#         # average = int(sumValues / len(sentenceValue)) 

#     # Storing sentences into our summary. 
#     summary = '' 
#     for sentence in sentences: 
#         if (sentence in sentenceValue) and (sentence in top_n_sentences(sentenceValue)): 
#             summary += " " + sentence 

#     topics = sent_tokenize(summary)
#     return topics

# def save_to_json(data, fname):
#     def convert_numpy_to_list(obj):
#         if isinstance(obj, np.ndarray):
#             return obj.tolist()
#         if isinstance(obj, dict):
#             return {k: convert_numpy_to_list(v) for k, v in obj.items()}
#         return obj
#     data_serializable = convert_numpy_to_list(data)
#     with open(fname, 'w') as f:
#         json.dump(data_serializable, f, indent=4)


# def replace_unicode_chars_in_text(text):
#     lines = text.split('\n')
#     processed_lines = [
#         ''.join(' ' if ord(c) >= 128 or ord(c) < 32 else c for c in line)
#         for line in lines
#     ]
#     processed_text = ' '.join(processed_lines)
#     return processed_text

# def generate_index1(data_directory):
#     if os.path.exists(index_folder + '/index1.json'):
#         with open(index_folder + '/index1.json', "r") as file:
#             index1 = json.load(file)
#     else:
#         index1 = {}
        
#     files = os.listdir(data_directory)
#     pdf_files = [file for file in files if file.lower().endswith('.pdf')]

#     # print(pdf_files)
#     for i,pdf_file in enumerate(pdf_files):
#         if pdf_file not in index1:
#             j = len(index1)
#             index1[j+1] = pdf_file
#     save_to_json(index1,index_folder + '/index1.json')



# def generate_indexes(data_directory, index_folder):

#     with open(os.path.join(index_folder, 'index1.json'), "r") as file1:
#       index1 = json.load(file1) 

#     if os.path.exists(index_folder+"/index3.json"):
#         with open(os.path.join(index_folder, 'index3.json'), "r") as file3:
#             index3_m = json.load(file3)
#     else:
#         index3_m = {}

#     indexes = [index_folder + "/index2",index_folder + "/index3",index_folder + "/index4",index_folder + "/index5"]
#     for fol in indexes:
#         if not os.path.exists(fol):
#             os.makedirs(fol)
        
#     for id, pdf_file in index1.items():
#         index2_i = {}
#         index3_i = {}
#         index4_i = {}
#         index5_i = {}

        
#         pdf_path = data_directory+'/'+pdf_file
        
        
#         if os.path.exists(pdf_path):
#             print("pdf conversion--->")
#             try:
#                 pages = convert_from_path(pdf_path, poppler_path=cpath+"/poppler-24.02.0/Library/bin")
#             except:
#                 pages = convert_from_path(pdf_path)
                
#             for page_num, page_image in enumerate(pages):
#                 text = pytesseract.image_to_string(page_image)
#                 if len(text) != 0:
#                     text = replace_unicode_chars_in_text(text=text)
#                     sentences = sent_tokenize(text)
#                     sentence_embeddings = sentence_model.encode(sentences=sentences)
#                     summary = summarise_page_content(text)
#                     topics_embeddings = sentence_model.encode(summary)

#                     index2_i[f'{page_num + 1}'] = summary
#                     index3_i[f'{page_num + 1}'] = topics_embeddings
#                     index5_i[f'{page_num + 1}'] = sentence_embeddings
#                     mean_embedding = np.mean(topics_embeddings, axis=0)
                    
#                     # Check if the mean embedding contains NaNs
#                     if not np.isnan(mean_embedding).any():
#                         index3_m[f"{id}_{page_num + 1}"] = mean_embedding
#                     else:
#                         index3_m[f"{id}_{page_num + 1}"] = mean_embedding

                    
#                     index4_i[f'{page_num + 1}'] = text
          

#             index4_i = replace_unicode_chars_in_dict(index4_i)
#             save_to_json(index2_i, os.path.join(index_folder, f'index2/doc_{id}.json')) 
#             save_to_json(index3_i, os.path.join(index_folder, f'index3/doc_{id}.json'))
#             save_to_json(index3_m, os.path.join(index_folder, 'index3.json')) 
#             save_to_json(index4_i, os.path.join(index_folder, f'index4/doc_{id}.json')) 
#             save_to_json(index5_i, os.path.join(index_folder, f'index5/doc_{id}.json')) 
#         else: 
#             print(f'{pdf_path}, already indexed') 

# # def generate_indexes(data_directory):
# #     index3_m = {}
# #     with open(index_folder + '/index1.json', "r") as file:
# #         index1 = json.load(file)
        
# #     # pdf_files = index1.values()
# #     for id,pdf_file in index1.items():
# #         index2_i={}
# #         index3_i={}
# #         index4_i={}
# #         # index5_i = pd.DataFrame(columns=['Page','Embeddings'])
# #        #AYUSH change start
# #         index5_i = {}
       
# #         doc = fitz.open(data_directory + '/' + pdf_file)
# #         for page_num in range(len(doc)):
# #             page = doc.load_page(page_num)
# #             text = page.get_text()
# #             if len(text) != 0:
# #                 # summary = summarize_text(text)
# #                 text = replace_unicode_chars_in_text(text=text)
# #                 sentences = sent_tokenize(text)
# #                 sentence_embeddings = sentence_model.encode(sentences=sentences)
# #                 summary = summarise_page_content(text)
# #                 topics_embeddings = sentence_model.encode(summary)

# #                 index2_i[f'{page_num + 1}'] = summary
# #                 index3_i[f'{page_num + 1}'] = topics_embeddings
# #                 # index5_i.loc[len(index5_i)] = [page, sentence_embeddings]
# #                 index5_i[f'{page_num + 1}'] = sentence_embeddings
# #                 mean_embedding = np.mean(topics_embeddings, axis=0)
                
# #                 # Check if the mean embedding contains NaNs
# #                 if not np.isnan(mean_embedding).any():
# #                     index3_m[str(id) + "_" + str(page_num + 1)] = mean_embedding
                
# #                 index4_i[f'{page_num + 1}'] = text
                
# #             # save_to_json(index4_i,index4 + f'index4_{id}.json') 
# #         doc.close()
# #         index4_i = replace_unicode_chars_in_dict(index4_i)
# #         save_to_json(index2_i,index_folder + f'/index2/doc_{id}.json') 
# #         save_to_json(index3_i,index_folder + f'/index3/doc_{id}.json')
# #         save_to_json(index3_m,index_folder + f'/index3.json') 
# #         save_to_json(index4_i,index_folder + f'/index4/doc_{id}.json') 
# #         # index5_i.to_csv(index_folder + f'/index5/doc_{id}.csv',index=False)
# #         save_to_json(index5_i,index_folder + f'/index5/doc_{id}.json') 
# #          #AYUSH change end



# def move_processed_files(source_dir,destination_dir):
#     # source_dir = "rag/data/unprocessed_docs"
#     # destination_dir = "rag/data/processed_docs"
#     # List all files in the source directory
#     files = os.listdir(source_dir)
#     pdf_files = [file for file in files if( file.endswith('.pdf') or file.endswith('.json'))]
#     # Move each file from the source directory to the destination directory
#     for file in pdf_files:
#         source_file = os.path.join(source_dir, file)
#         destination_file = os.path.join(destination_dir, file)
#         shutil.move(source_file, destination_file)


# def build_indices(data_directory):
#     generate_index1(data_directory=data_directory)
#     generate_indexes(data_directory=data_directory,index_folder=index_folder)
#     move_processed_files(unprocessed_folder,processed_folder)


# # def doc_indexing():
# #     cpath = os.path.dirname(os.path.abspath(__file__))
# #     processed_directory = cpath+'/rag/data/processed_docs'
# #     unprocessed_directory = cpath+'/rag/data/unprocessed_docs'
# #     print("processed---->", processed_directory)
# #     items_in_processed = os.listdir(processed_directory)
# #     items_in_unprocessed = os.listdir(unprocessed_directory)
# #     # pdf_files_in_processed = [file for file in items_in_processed if file.endswith('.pdf')]
# #     # pdf_files_in_unprocessed = [file for file in items_in_unprocessed if file.endswith('.pdf')]
# #     build_indices(data_directory=unprocessed_directory)
# #     print(messages['build_index'])

# def doc_indexing():
#     build_indices(data_directory=unprocessed_folder)
#     print(messages['build_index'])

# # doc_indexing()