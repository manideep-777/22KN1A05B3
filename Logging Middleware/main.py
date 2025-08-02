from flask import Flask,request,jsonify
from pymongo import MongoClient
import secrets

MONGO_URI="mongodb://localhost:27017/"
app=Flask(__name__)
client=MongoClient(MONGO_URI)
db=client['shortner_db']
user_collection=db['user']
log_collection=db['log']

def generate_client_id_and_client_secret():
    client_id=secrets.token_hex(32)
    client_secret=secrets.token_hex(16)
    return client_id,client_secret

def generate_token():
    token=secrets.token_hex(128)
    return token

def generate_log_id():
    log_id=secrets.token_hex(32)
    return log_id

@app.route('/evaluation-service/register',methods=['POST'])
def register():
    data=request.get_json()
    email=data.get('email')
    name=data.get('name')
    mobileNo=data.get('mobileNo')
    githubUsername=data.get('githubUsername')
    rollNo=data.get('rollNo')
    accessCode=data.get('accessCode')
    if not name or not email or not mobileNo or not githubUsername or not rollNo or not accessCode:
        return jsonify({'error':'All fields are required'}),400
    existing = user_collection.find_one({'email': email})
    if existing:
        return jsonify({'error':'Username already exists'}),400
    client_id, client_secret=generate_client_id_and_client_secret()
    user_collection.insert_one({
        'name': name,
        'email': email,
        'mobileNo': mobileNo,
        'githubUsername': githubUsername,
        'rollNo': rollNo,
        'accessCode': accessCode,
        'client_id': client_id,
        'client_secret': client_secret
    })
    return jsonify({
        "email": email,
        'name': name,
        'rollNo': rollNo,
        'accessCode': accessCode,
        'client_id': client_id,
        'client_secret': client_secret,
    }),201


@app.route('/evaluation-service/auth',methods=['POST'])
def auth():
    data=request.get_json()
    email=data.get('email')
    name=data.get('name')
    rollNo=data.get('rollNo')
    accessCode=data.get('accessCode')
    client_id=data.get('client_id')
    client_secret=data.get('client_secret')
    if not name or not email or not client_id or not client_secret or not rollNo or not accessCode:
        return jsonify({'error':'All fields are required'}),400
    user=user_collection.find_one({'email':email})
    if user:
        return jsonify({'error':'Username not found'}),400
    if user['client_id']!=client_id or user['client_secret']!=client_secret:
        return jsonify({'error':'Invalid client credentials'}),401
    token=generate_token()
    return jsonify({
        'token_type': 'Bearer',
        'access_token': token,
        'expires_in': 1800,
    }), 200

@app.route('/evaluation-service/logs',methods=['POST'])
def auth():
    data=request.get_json()
    stack=data.get('stack')
    level=data.get('level')
    package=data.get('package')
    message=data.get('message')
    if not stack or not level or not package or not message:
        return jsonify({'error':'All fields are required'}),400
    log_id = generate_log_id()
    log_collection.insert_one({
        'log_id': log_id,
        'stack': stack,
        'level': level,
        'package': package,
        'message': message,
    })
    return jsonify({
        'log_id': log_id,
        'message': 'log created successfully'
    }), 200

@app.route('/')
def server_run():
    return 'server was running.....'

if __name__=='__main__':
    app.run(debug=True)