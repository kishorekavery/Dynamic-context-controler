# import torch
# from transformers import BertTokenizer, BertModel
# from sklearn.metrics.pairwise import cosine_similarity
# import numpy as np

# # Load pre-trained BERT model and tokenizer
# tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
# model = BertModel.from_pretrained('bert-base-uncased')

# # Function to get BERT embeddings
# def get_embeddings(text):
#     inputs = tokenizer(text, return_tensors='pt', truncation=True, padding=True)
#     with torch.no_grad():
#         outputs = model(**inputs)
#     # Take the mean of the token embeddings
#     embeddings = outputs.last_hidden_state.mean(dim=1)
#     return embeddings

# # Function to perform semantic search
# def semantic_search(paragraph, input_text):
#     # Tokenize input text and get token length
#     input_tokens = tokenizer.tokenize(input_text)
#     input_token_length = len(input_tokens)
    
#     # Split paragraph into sub-sequences of the same token length
#     paragraph_tokens = tokenizer.tokenize(paragraph)
#     sub_sequences = [
#         tokenizer.convert_tokens_to_string(paragraph_tokens[i:i + input_token_length])
#         for i in range(len(paragraph_tokens) - input_token_length + 1)
#     ]
    
#     # Get embeddings for input text
#     input_embedding = get_embeddings(input_text)
    
#     # Calculate similarity scores
#     highest_score = -1
#     best_sequence = ""
#     for sub_sequence in sub_sequences:
#         sub_sequence_embedding = get_embeddings(sub_sequence)
#         score = cosine_similarity(input_embedding, sub_sequence_embedding)
#         if score > highest_score:
#             highest_score = score
#             best_sequence = sub_sequence
    
#     return best_sequence, highest_score

# # Example usage
# paragraph = "Your large paragraph text here."
# input_text = "Your search text here."
# best_sequence, score = semantic_search(paragraph, input_text)

# print(f"Best matching sequence: {best_sequence}")
# print(f"Semantic similarity score: {score}")