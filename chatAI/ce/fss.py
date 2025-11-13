import os, ast, json
from .text_preprocess import custom_preprocess, remove_stopwords, fileHandler, text_normalizer
from .botops import sentence_encrypter, get_embeddings
import shutil
import numpy as np
import requests
import random

# from transformers import AutoTokenizer, AutoModelForCausalLM
# model_path = "NousResearch/Llama-2-7b-chat-hf"
# tokenizer = AutoTokenizer.from_pretrained(model_path)
# model = AutoModelForCausalLM.from_pretrained(model_path)

# def ask_llm(org_query, context):
#     prompt = "answer from the given context information and do not use prior knowledge."
#     org_query = prompt + "{context:" + context +"}" + org_query

#     # Tokenize the prompt
#     inputs = tokenizer(prompt, return_tensors="pt")

#     # Generate response
#     max_length = 100  # Adjust as needed
#     output = model.generate(**inputs, max_length=max_length, num_return_sequences=1, pad_token_id=tokenizer.eos_token_id)

#     # Decode and print response
#     response = tokenizer.decode(output[0], skip_special_tokens=True)
#     print(response)
#     return response



def call_llm(org_query, context):
    # API endpoint URL
    api_url = 'http://localhost:5003/ai/llm'
    # api_url = 'http://genchat.us-east-2.elasticbeanstalk.com/ai/chat'

    # JSON data to be sent in the POST request
    payload = {
       "query": org_query,
       "context": context
    }

    # Convert payload to JSON format
    json_payload = json.dumps(payload)

    # Set headers (if required by the API)
    headers = {
        'Content-Type': 'application/json'
    }

    try:
        # Make POST request with JSON data
        response = requests.post(api_url, data=json_payload, headers=headers)

        # Check if the request was successful (status code 200)
        if response.status_code == 200:
            # Print the API response
            print("LLM Response:")
            print(response.content.decode())  # Print the JSON response
            return response.content.decode()

        else:
            print(f"Request failed with status code: {response.status_code}")

    except requests.RequestException as e:
        print(f"Request Exception: {e}")
        return random.choice(["Context is not clear to analyze, recommend to read the document.", "Unable to analyze the context, please refer the document."])




def symptom_check_api(org_query):
    # API endpoint URL
    api_url = 'http://localhost:5004/health/chat'
    # api_url = 'http://genchat.us-east-2.elasticbeanstalk.com/ai/chat'

    # JSON data to be sent in the POST request
    payload = {
       "query": org_query
    }

    # Convert payload to JSON format
    json_payload = json.dumps(payload)

    # Set headers (if required by the API)
    headers = {
        'Content-Type': 'application/json'
    }

    try:
        # Make POST request with JSON data
        response = requests.post(api_url, data=json_payload, headers=headers)
        print("fss out--->", response.json())

        # Check if the request was successful (status code 200)
        if response.status_code == 200:
            # Print the API response
            print("API Response:")
            print(response.json())  # Print the JSON response
            return response.json()["chat_response"]

        else:
            print(f"Request failed with status code: {response.status_code}")
            

    except requests.RequestException as e:
        print(f"Request Exception: {e}")
        return random.choice(["Unable to get any information.","Sorry, can't get relevant information."])


 

def instant_training(domain, que, ans, bot_name, server_path, userid):

    memory_path=server_path + "memory/"+ userid + "/" +bot_name+"/"
    domain_path=memory_path + 'domain_data.json'
    embed_path=memory_path + 'embed_data.json'

    domain_dict= json.loads(fileHandler(domain_path, "r").read())
    embed_dict = json.loads(fileHandler(embed_path, "r").read())

    stopwords = ast.literal_eval(fileHandler(server_path+"config/stopwords.txt","r").read())
    synset = ast.literal_eval(fileHandler(server_path+"config/synset.txt","r").read())
    gi_tags = ast.literal_eval(fileHandler(server_path+"config/gi_tags.txt","r").read())
    
    eq = sentence_encrypter(que); print(eq)
    cq, ct, cn, cl = text_normalizer(que, synset, gi_tags, stopwords, []); #print(cn)

    if domain not in domain_dict:
        domain_dict[domain]={}
    domain_dict[domain][eq]=[ans,cq,ct,cn,cl]

    qvector = np.array(get_embeddings([que]))
    embed_dict[eq] = qvector[0].tolist()

    with fileHandler(domain_path, 'w') as g: g.write(json.dumps(domain_dict))
    with fileHandler(embed_path, 'w') as g: g.write(json.dumps(embed_dict))

    return domain_dict, embed_dict


