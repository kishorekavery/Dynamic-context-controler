import os, ast

server_path=os.path.dirname(os.path.abspath(__file__))+"/va_memory/"

def generate_checkpoints(bot_name, converser_name):
    memory_path = server_path+"memory/"+bot_name
    converse_path = memory_path+"/"+"converse_data"+"/"+converser_name+".txt"
    converse_data = ast.literal_eval(open(converse_path,"r").read())
    checkpoints = []
    for s in converse_data:
        if converse_data[s]['expected_values']!=[]:
            for val in converse_data[s]['expected_values']:
                checkpoints.append(s + "|" +converse_data[s]["bot_query"]+ " = " + val)