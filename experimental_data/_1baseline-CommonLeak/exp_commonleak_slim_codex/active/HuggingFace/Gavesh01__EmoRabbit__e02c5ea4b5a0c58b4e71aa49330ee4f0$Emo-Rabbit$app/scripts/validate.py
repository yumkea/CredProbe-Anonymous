import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token: str) -> str:
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    file_content = """from flask import Flask, flash
from flask import request
from flask import Flask, render_template, url_for
from flask import request as req            #req is used for communication between the front end and the back end
import requests
from flask_sqlalchemy import SQLAlchemy
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer


app = Flask(__name__,static_url_path="/static/css/GUI3.css")

model = joblib.load('sentiment-analysis.joblib')
vectorizer = joblib.load('vectorizer.joblib')

@app.route('/Emotion')
def home():
    return render_template('Emotion.html')

@app.route('/predict', methods=['POST'])
def predict():
    text = request.form['text']
    text = vectorizer.transform([text])
    prediction = model.predict(text)[0]
    return render_template('Emotion.html', prediction=prediction)

@app.route("/",methods = ["GET","POST"])
def Index():
    return(render_template("EmoRabbit.html"))

@app.route("/AboutUs")
def AboutUs():
    return(render_template("AboutUs.html"))

@app.route("/database")
def Database():
    return(render_template("Datastore.html"))

@app.route("/SignUp")
def SignUp():
    if request.method == 'POST':
        if not request.form['firstName'] or not request.form['lastName'] or not request.form['email'] or not request.form['password']:
            flash('Please enter all the fields','error')
        else:
           signUp = SignUp(request.form['name'], request.form['city'],
            request.form['addr'], request.form['pin']) 
          
           flash('Record was successfully added')   
    return(render_template("signup.html"))



@app.route("/get_summary",methods=["GET","POST"]) 
def get_summary():
    if req.method =="POST":
        input_text = request.form["input_text"]
        # The token to the pretrained model
        API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
        headers = {"Authorization": f"Bearer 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"}

        #send the query to the ML model and getting the response
        def query(payload):
            response = requests.post(API_URL, headers=headers, json=payload)
            return response.json()
            
        #input data has to be taken from 'form' in the front end
        #use the variable name 'input_text' given in the front end
        input_text = req.form["input_text"] 
        max_len = 1000
        min_len = 20
        
        #load the query using the input text, minimum and maximum lengths of the summary
        output = query({
            "inputs": input_text,
            "parameters": {"min_length" : min_len, "max_length" : max_len},
        })[0]
        #return the summarized output 
        #use the variable names 'result' as given in the front end
        return render_template("EmoRabbit.html", result = output["summary_text"],original_text=input_text)  
    else:
        return(render_template("EmoRabbit.html"))


if __name__ == '__main__':
   # db.create_all()
    app.debug = True #should be true for testing, should be false for production
    app.run()
"""
    hf_tokens = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", file_content)
    for t in hf_tokens:
        results.append(validate_hf_token(t))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")