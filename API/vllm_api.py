# from flask import Flask, request, jsonify
# from flask_cors import CORS, cross_origin
# import os
# from langchain_community.llms import VLLM
# from langchain_core.callbacks import CallbackManager, StreamingStdOutCallbackHandler

# cpath = os.path.abspath(os.getcwd())
# app = Flask(__name__)
# CORS(app)

# # Load the model
# model_name = "TheBloke/Mistral-7B-v0.1-GPTQ"
# # model_name="TheBloke/Llama-2-7B-AWQ"   
# # model_name="astronomer/Llama-3-8B-GPTQ-4-Bit" 

# llm = VLLM(
#     model=model_name,
#     trust_remote_code=True,  # mandatory for hf models
#     max_new_tokens=2000,
#     top_k=0.95,
#     top_p=0.8,
#     temperature=0.8,
# )

# @app.route('/ai/llm', methods=['POST'])
# @cross_origin(origin='*')
# def llm_endpoint():
#     req = request.json
#     print("API input--------------->", req)
    
#     query = req.get("query", "").strip()
#     context = req.get("context", "").strip()
    
#     # if not query or not context:
#     #     return jsonify({'error': 'Query and context are required'}), 400

#     SYS_PROMPT = (
#         "Don't get your own answers, You are an assistant for answering questions from the context, "
#         "context having a bunch of sentences. Provide a conversational answer from it ,and the output would be in 2 lines, "
#         "If you don't get the answer from context, just say 'I do not know.' Don't make a mess output. "
#         "I need a monopoly answer don't give multiple answer."
#     )
    
#     PROMPT = f"\nQuestion: {query}\nContext: {context}"
#     template = SYS_PROMPT + PROMPT

#     try:
#         response = llm.invoke(template)
#         return jsonify({'response': response})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# if __name__ == '__main__':
#     app.run(port=5005, debug=True)


