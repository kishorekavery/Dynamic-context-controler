from flask import Flask, request, render_template
from flask_cors import CORS, cross_origin
from llama_cpp import Llama
import os
# import torch

# Set the CUDA device
os.environ['CUDA_VISIBLE_DEVICES'] = '0'  # Replace with your GPU ID

# cpath = os.path.abspath(os.getcwd())
app = Flask(__name__)
# cwd = os.getcwd()
# print('-------->',cwd)
# Load the model and tokenizer
# basemodel=cwd+'/API/models/mistral-7b-instruct-v0.2.Q4_0.gguf'

@app.route('/ai/llm', methods = ['POST'])
@cross_origin(origin='*')   
def llm():
    # response={}
    req = request.json; print("API input--------------->", req)
    query = req["query"].strip()
    context = req["context"].strip()
    

    
    prompt = f'''[/INST] <<SYS>> Get the answer from the context presisely for the given query, don't answer from your prior knowledge <</SYS>>
    \n query:{query} \n context: {context}.[/INST]'''   
    print('-------> LLM_Loading')
   # Set gpu_layers to the number of layers to offload to GPU. Set to 0 if no GPU acceleration is available on your system.
    llm = Llama.from_pretrained(
    repo_id="TheBloke/Mistral-7B-Instruct-v0.2-GGUF",
    filename="*Q4_0.gguf",
    n_ctx=3584,  # The max sequence length to use - note that longer sequence lengths require much more resources
    n_threads=16,            # The number of CPU threads to use, tailor to your system and the resulting performance
    n_gpu_layers=64,
    n_batch=512, 
    verbose=False
)

    # Simple inference example
    output = llm(
    prompt, # Prompt
    max_tokens=350,  # Generate up to 512 tokens
    stop=["</s>"],   # Example stop token - not necessarily correct for this specific model! Please check before using.
    echo=False     # Whether to echo the prompt
    )
    print(output['choices'][0]['text'])
    return str(output['choices'][0]['text'])

if __name__ == '__main__':
    app.run(port=5003, debug=True)
