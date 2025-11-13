import json
import requests


url1 = "https://api.infermedica.com/v3/parse"
url2 = "https://api.infermedica.com/v3/diagnosis"

headers = {"App-Id":"d74e9eca",
    "App-Key":"b7af110d32fc332337ed42398408fe94",
    "Interview-Id":"d083e76f-3c29-44aa-8893-587f3691c0c5",
    'Content-Type':'application/json'}

data = {'text': 'i feel stomach pain but no coughing today', "sex": "male", "age": {"value": 30}}

r1 = requests.post(url1, headers=headers, data=json.dumps(data))
rdata = r1.json()['mentions']
# print(r1.status_code)
print(r1.json())

# symptoms = [{'id': 's_13', 'choice_id': 'present'}, {'id': 's_102', 'choice_id': 'absent'}]
symptoms=[]
for r in rdata:
    symptoms.append({'id':r['id'],  'choice_id':r['choice_id']})
print(symptoms)

que = {"evidence": symptoms, "sex": "male", "age": {"value": 30}}
response = requests.post(url2, headers=headers, data=json.dumps(que)).json()

print(response["question"])
print(response["question"]["text"])  # actual text of the question
print(response["question"]["items"])  # list of related evidence with possible answers
print(response["question"]["items"][0]["id"])
print(response["question"]["items"][0]["name"])
print(response["question"]["items"][0]["choices"])  # list of possible answers
print(response["question"]["items"][0]["choices"][0]["id"])  # answer id
print(response["question"]["items"][0]["choices"][0]["label"])  # answer label

# Check the "should_stop" flag
print(response["should_stop"])