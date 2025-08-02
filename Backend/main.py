from flask import Flask,request,jsonify
from pymongo import MongoClient, ASCENDING
import datetime

MONGO_URI="mongodb://localhost:27017/"
app=Flask(__name__)
client=MongoClient(MONGO_URI)
db=client['shortner_db']
user_collection=db['user']
shorturl_collection=db['shorturl']

try:
    shorturl_collection.create_index(
        [("expireAt", ASCENDING)],
        expireAfterSeconds=0,
        name="expire_index" 
    )
    print("index created")
except Exception as e:
    print(f"Error creating index: {e}")

@app.route('/shorturls', methods=['POST'])
def shorturls():
    data=request.get_json()
    url=data.get('url')
    validity=data.get('validity')
    shortcode=data.get('shortcode')
    if not url or not validity or not shortcode:
        return jsonify({'error':'All fields are required'}),400
    existing=shorturl_collection.find_one({'shortcode':shortcode})
    if existing:
        return jsonify({'error':'Shortcode already exists'}),400
    shortLink="http://127.0.0.1:5001/"+shortcode
    expiry=datetime.datetime.now()+datetime.timedelta(minutes=validity)
    shorturl_collection.insert_one({
        'url': url,
        'validity': validity,
        'shortcode': shortcode,
        'shortLink' : shortLink,
        'createdAt': datetime.datetime.now(),
        'expireAt': expiry,
        'total_clicks': 0,
        'clicks': []
    })
    return jsonify({
        'shortLink' : shortLink,
        'expiry': expiry
    })

@app.route('/<shortcode>', methods=['GET'])
def get_shorturl(shortcode):
    shorturl=shorturl_collection.find_one({'shortcode':shortcode})
    total_clicks=shorturl['total_clicks']+1
    clicks=shorturl['clicks']
    clicks.append({'click_no':total_clicks,'ip':request.remote_addr,'timestamp':datetime.datetime.now()})
    shorturl_collection.update_one({'shortcode':shortcode},{'$set':{'total_clicks':total_clicks,'clicks':clicks}})
    if shorturl:
        return jsonify({'url': shorturl['url']}), 200
    else:
        return jsonify({'error': 'Shortcode not found'}), 404

@app.route('/shorturls/<code>',methods=['GET'])
def get_shorturl_details(code):
    shorturl=shorturl_collection.find_one({'shortcode':code})
    if shorturl:
        shorturl['_id']=str(shorturl['_id'])
        return (shorturl),200
    else:
        return jsonify({'error':'Shortcode not found'}),404


@app.route('/')
def server_run():
    return 'server was running.....'

if __name__=='__main__':
    app.run(host='0.0.0.0',port=5001,debug=True)