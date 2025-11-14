from langchain_core.prompts import PromptTemplate
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np 
import markdown
from langchain_community.embeddings import (
    HuggingFaceEmbeddings
)

embeddings = HuggingFaceEmbeddings(
    model_name = 'sentence-transformers/paraphrase-MiniLM-L6-v2', 
    model_kwargs = {'device': "cpu"}
)

# system_prompt = """You are a helpful assistant, you will use the provided context to answer user questions.
# Read the given context before answering questions and think step by step. If you can not answer a user question based on 
# the provided context, inform the user. Do not use any other information for answering user. Provide a detailed answer to the question within 50 words."""

def similarity_score(vector1, vector2):
    vector1 = np.array(vector1).reshape(1, -1)
    vector2 = np.array(vector2).reshape(1, -1)
    similarity_matrix = cosine_similarity(vector1, vector2)
    similarity = similarity_matrix[0, 0]
    return similarity*100

def embed(sentence):
    return embeddings.embed_query(sentence)


def convert_to_html(text):
    return markdown.markdown(text)

system_prompt = """You are a knowledgeable assistant designed to answer user queries based on relevant retrieved context. Carefully read the provided documents and generate clear, precise, and informative answers supported by the context. Avoid hallucinations and clearly indicate when information is not available."""

def get_prompt_template(system_prompt=system_prompt, promptTemplate_type=None, history = None, current_query = None):

    sim_score = similarity_score(embed(current_query),embed(history))
    print("sim_score--->",sim_score)

    if sim_score < 70:
        history = False

    if promptTemplate_type == "llama":
    #     B_INST, E_INST = "[INST]", "[/INST]"
    #     B_SYS, E_SYS = "<<SYS>>\n", "\n<</SYS>>\n\n"
        # SYSTEM_PROMPT = B_SYS + system_prompt + E_SYS
        SYSTEM_PROMPT = system_prompt 
        if history:
            instruction = """
            History: {history} \n
            --------------------------------------------------------
            \n Context: {context}
            --------------------------------------------------------
            \n
            User: {question}\n
            Response:"""

            prompt_template = SYSTEM_PROMPT + instruction 
            prompt = PromptTemplate(input_variables=["history", "context", "question"], template=prompt_template)
        else:
            instruction = """
            Context: {context} \n
            --------------------------------------------------------
            \n
            User: {question}\n
            Response:"""

            prompt_template = SYSTEM_PROMPT + instruction 
            prompt = PromptTemplate(input_variables=["context", "question"], template=prompt_template)
    elif promptTemplate_type == "mistral":
        B_INST, E_INST = "<s>[INST] ", " [/INST]"
        if history:
            prompt_template = (
                B_INST
                + system_prompt
                + """
    
            Context: {history} \n {context}
            User: {question}"""
                + E_INST
            )
            prompt = PromptTemplate(input_variables=["history", "context", "question"], template=prompt_template)
        else:
            prompt_template = (
                B_INST
                + system_prompt
                + """
            
            Context: {context}
            User: {question}"""
                + E_INST
            )
            prompt = PromptTemplate(input_variables=["context", "question"], template=prompt_template)
    else:
        # change this based on the model you have selected.
        if history:
            prompt_template = (
                system_prompt
                + """
    
            Context: {history} \n {context}
            User: {question}
            Answer:"""
            )
            prompt = PromptTemplate(input_variables=["history", "context", "question"], template=prompt_template)
        else:
            prompt_template = (
                system_prompt
                + """
            
            Context: {context}
            User: {question}
            Answer:"""
            )
            prompt = PromptTemplate(input_variables=["context", "question"], template=prompt_template)
    return prompt



