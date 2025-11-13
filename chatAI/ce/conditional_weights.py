#import ast

def get_risk_score(cc_data, converse_data):
    
    risk_score = 0; weight_dict={}; collected_data = cc_data['data']
    
    for param in converse_data:
        options = converse_data[param]['expected_values']
        if options != []:
            if "=" in options[0]:
                value_pairs = [pair.split("=") for pair in options]
                weight_dict[param]={}
                for pair in value_pairs:
                    if len(pair) == 2:
                        weight_dict[param][str(pair[0]).strip().lower()]=float(str(pair[1]).strip())
             
                if param in collected_data:
                    response=[]
                    if converse_data[param]['param_type'].strip() == 'yes_or_no':
                        if converse_data[param]['value_to_yes'].strip() in collected_data[param]:
                            response = ['yes']
                        elif converse_data[param]['value_to_no'].strip() in collected_data[param]:
                            response = ['no']
                        else:
                            response = collected_data[param]
                    else:
                            response = collected_data[param]
                            
                    for choice in response:
                        if choice in weight_dict[param]:
                            risk_score = risk_score + weight_dict[param][choice]
                            print(choice, risk_score)
    
    return risk_score


#test_cc = {'stage': 0, 
#             'data': {'name': ['ab'], 'contact': ['12'], 'age': ['<60'], 
#                      'gender': ['male'], 'location': ['wa'], 
#                      'q1': ['diabetes', 'copd'], 'q2': ['fever', 'cough'], 
#                      'q3': ['Found other symptoms such as chest pain, abdominal pain, nausea, vomiting, diarrhea, etc.'], 
#                      'q4': ['no'], 'q5': ['international low risk']}
#             }
#             
#
#conpath = "C:\\Users\\Dell\\Downloads\\chatbot_AI\\va_memory\\memory\\test\\converse_data\\trg_covid19.txt"  
#test_con = ast.literal_eval(open(conpath,"r").read())
#
#get_risk_score(test_cc, test_con)