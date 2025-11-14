import os
from .prompt import get_prompt_template
# from prompt import get_prompt_template
# from . import s3ops
import shutil
# from langchain_community.llms.ctransformers import CTransformers
from langchain_community.llms.llamacpp import LlamaCpp
from langchain_core.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
# from langchain_classic.chains.llm import LLMChain
import re

cpath=os.path.dirname(os.path.abspath(__file__))



# from transformers import T5ForConditionalGeneration, T5Tokenizer
# # Load the pre-trained T5 model and tokenizer
# model_name = "t5-small"  # You can use "t5-base" or "t5-large" for larger models
# t5_tokenizer = T5Tokenizer.from_pretrained(model_name)
# t5_model = T5ForConditionalGeneration.from_pretrained(model_name)

# def summarize(paragraph, max_words=500):
#     # Prepare the text for T5 model input
#     input_text = "summarize: " + paragraph

#     # Tokenize the input text
#     inputs = t5_tokenizer.encode(input_text, return_tensors="pt", max_length=1024, truncation=True)

#     # Generate the summary (set max_length according to max_words)
#     summary_ids = t5_model.generate(inputs, max_length=max_words, min_length=100, length_penalty=2.0, num_beams=4, early_stopping=True)
#     summary = t5_tokenizer.decode(summary_ids[0], skip_special_tokens=True)
#     return summary


# llm_model = "llama-2-7b-chat.ggmlv3.q4_0.bin"
llm_model = "llama-3.2-1b-instruct-q8_0.gguf"
#model download from s3
# fk = "te/libs/"+llm_model
# if not os.path.exists(cpath+"/models"):
#     os.mkdir(cpath+"/models")
# if not os.path.exists(cpath+"/models/"+llm_model):
#     s3ops.s3_download(fk, llm_model)
#     shutil.move(llm_model, cpath+"/models/"+llm_model)

#model load to llm chain
model_path = cpath+"/models/"+llm_model
# model_path = cpath+"/models/llama-2-13b-chat.ggmlv3.q4_0.bin"
# llm = CTransformers(model=model_path, 
#                     model_type='gguf', 
#                     callbacks=[StreamingStdOutCallbackHandler()], 
#                     config={'max_new_tokens': 1000,
#                             'temperature': 0.7,
#                             'repetition_penalty': 1.1,
#                             'context_length': 2000}
#                     )

llm = LlamaCpp(model_path=model_path
                , n_ctx=2000
                , n_gpu_layers=0
                , temperature=0.7
                , top_p=0.95
                , max_tokens=1000
                , streaming=True
                , callbacks=[StreamingStdOutCallbackHandler()]
                )



def invoke_llm(context, query, past_response = ""):
    pt = get_prompt_template(promptTemplate_type = "llama", history = past_response, current_query = query)
    # context = summarize(context)
    try:
        prompt = {"history":past_response, "context":context, "question":query}; print('llm_context--->',context)
    except:
        prompt = {"context":context, "question":query}; print('llm_context--->',context )
    # llm_chain = LLMChain(prompt=pt, llm=llm)
    # print(type(prompt), type(llm))
    llm_chain = pt | llm
    llm_response = llm_chain.invoke(prompt)
    print(type(llm_response))
    return llm_response

# from transformers import AutoTokenizer, AutoModelForCausalLM
# model_path = "NousResearch/Llama-2-7b-chat-hf"
# llm_tokenizer = AutoTokenizer.from_pretrained(model_path)
# llm_model = AutoModelForCausalLM.from_pretrained(model_path)

# def ask_llm(prompt):
#     # Tokenize the prompt
#     inputs = llm_tokenizer(prompt, return_tensors="pt")

#     # Generate response
#     max_length = 100  # Adjust as needed
#     output = llm_model.generate(**inputs, max_length=max_length, num_return_sequences=1, pad_token_id=llm_tokenizer.eos_token_id)

#     # Decode and print response
#     response = llm_tokenizer.decode(output[0], skip_special_tokens=True)
#     print(response)
#     return response