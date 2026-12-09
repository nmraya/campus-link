from flask_cors import CORS
from flask import Flask, jsonify, request, session #Flask allows us to create our web app
import os
from werkzeug.security import generate_password_hash, check_password_hash
#jsonify converts Python data into a JSON HTTP response
from flask_sqlalchemy import SQLAlchemy #imported SQLAlchemy, allows us to interact with
#SQL database using Python classes and objects instead of writing manual SQL queries
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)#creates instance of Flask application
CORS(app, origins=["http://localhost:5173"], supports_credentials=True)


key = os.getenv("SECRET_KEY") #retrieve environment variable SECRET_KEY store it in key
if not key:
    raise RuntimeError("SECRET_KEY environment variable is not set")

app.secret_key = key #assign as app.secret_key bc it is predefined attribute of Flask app
#if we just assigned secret_key = key or left it as key, we couldnt sign and verify cookies

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

#REMEMBER USE module.function(argument) !!! *****

#Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///campuslink.db"#connect to database campuslink.db
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False 

db = SQLAlchemy(app)

@app.before_request
def protect_against_csrf():
    if request.method in ["POST", "PATCH", "PUT", "DELETE"]:
        origin = request.headers.get("Origin")

        if origin and origin not in ["http://localhost:5173"]:
            return jsonify({"error": "Unauthorized origin"}), 403

        if request.path != "/api/logout" and not request.is_json:
            return jsonify({"error": "JSON required"}), 415

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)#permanent identifer(cant be changed easily)
    username = db.Column(db.String(80), unique=True, nullable=False)#unique(cant have dupe), changeable username
    email = db.Column(db.String(120), unique=True, nullable=False)
    #dont use primary_key=True for username as if the user wants to change, doing
    #primary_key would make it harder for the user to change their username as we would
    #have to account for every other table referencing that username through a foreign key
    password_hash = db.Column(db.String(255), nullable=False)
    major = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)


@app.route("/")
def home():
    return jsonify ({"message": "Welcome to CampusLink!"})
    #when someone sends a GET request to /, flask executes home() function and returns
    #the JSON response 
    

@app.route("/api/register", methods = ["POST"])#create a new user using POST method
def register():
    data = request.get_json(silent = True)#retrieves JSON data sent by the frontend
    #silent = True returns None instead of raising error if JSON is missing

    if not isinstance(data, dict)or not data:
        return jsonify({"error": "Invalid request data"}), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    #extracts the info from frontend and stores into Python variables


    if not isinstance(username,str) or not username.strip():
        return jsonify ({"error": "Invalid username"}), 400
    
    username = username.strip()

    if len(username) > 80:
        return jsonify({"error": "Error username is too long"}), 400

    if not isinstance(email,str) or not email.strip():
        return jsonify({"error": "Invalid email"}), 400

    email = email.strip().lower()

    if len(email) > 120:
        return jsonify({"error": "Email too long"}), 400

    if "@" not in email:
        return jsonify({"error": "Please enter valid email"}), 400

    if not isinstance(password, str) or not password.strip():
        return jsonify({"error": "Invalid password"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if len(password) > 128:
        return jsonify({"error": "Password is too long"}), 400

    if User.query.filter_by(username=username).first():#check our database to see if username
    #entered matches username already entered in database 
    #left username = database column we're searching; right username = variable containing
    #username entered by user
        return jsonify({"error": "Username already exists"}), 409
    if User.query.filter_by(email=email).first():#same for email
        return jsonify({"error": "Email already exists"}), 409
                #*** the reason we have these even though we already made them unique
                #so they cant be duplicated, is so the USER can see they already exist
                #using an error message 

    #checks to see if info has been entered and username and email are valid 
    
    hashed_password = generate_password_hash(password)#this function automatically
    #hashes and salts the password using our import from the top

    #NOTHING HAS BEEN INSERTED INTO DATABASE YET THOUGH!!! ****

    new_user = User(
        username=username,
        email=email,
        password_hash=hashed_password#ONLY SAVING HASHED PASSWORD IN DATABASE
    )#create an instance of our User model

    try:
        db.session.add(new_user)
        db.session.commit()
    
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Username or email already exists"}), 409

    return jsonify({"message": "User registered successfully"}), 201

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)#get the data from the front end

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Not requested data"}), 400
    
    username = data.get("username")

    password = data.get("password")
    #we use POST if we AREN'T creating a new user in our database AS 
    #***POST can ALSO be used to submit data to a server for processing 

    #during login, we are submitting sensitive information like username & password
    #IF we used GET, we would typically pass that information through the URL
    #that poses a security risk as URL's can appear in browser history & server logs

    #with POST, we send the credentials in request body instead, still need HTTPS to 
    #encrypt request (also logging in changes the user's authentication state by
    #establishing a session, so POST is appropriate)

    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Invalid username"}), 400

    username = username.strip()
    #need to strip username here too to compare it to our username from data table

    
    
    if not isinstance(password, str) or not password.strip():
        return jsonify({"error": "Invalid password"}), 400
    #dont strip password here bc we want to preserve original paassword
    #its fine in conditional bc it doesn't modify original variale

    if len(username) > 80 or len(password) > 128:
        return jsonify({"error": "Invalid credentials"}), 400

    user = User.query.filter_by(username=username).first()
    #compare left username (username from our data table) to right username (from front end)
    #.first() retrieves first matching record, or returns None if no match exists,
    #store the entire matching User object, not just the usernmae 

    #becomes 
    #user = User.query.filter_by(username="testuser").first()
    #filter_by() defines the search condition 
    #first() executes query and retrieves the result
    #user then contains the entire User object -> ID, username, email, password hash

    #so line above is equivalent to
    #SELECT * FROM user
    #WHERE username = 'testuser'
    #LIMIT 1;

    if not user or not check_password_hash(user.password_hash, password):
    #if NO matching user was found in our database
    
    #OR if the password entered by the user does NOT match the stored password hash
    #if EITHER condition is true, reject login attempt
    #check_password_hash() returns a Bool
        return jsonify({"error": "Invalid username or password"}), 401

    session.clear() #clears previous session data

    session["user_id"] = user.id #right side retrieves user's unique database ID
    #session["user_id"] stores that ID in their session

    return jsonify({"message": "Login successful"}), 200#return as a dict with key and value
    
@app.route("/api/logout", methods = ["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200

@app.route("/api/me", methods=["GET"])
def retrieve_info():
    
    user_id = session.get("user_id")#FIRST RETRIEVE USER_ID FROM SESSION!!!!
    #need to know WHICH user is requesting info

    if not user_id:#THATS HOW WE CHECK HERE, using info above
        return jsonify({"message": "User ID does not exist"}), 401
    
    user = User.query.filter_by(id=user_id).first()#if above is false, check to
    #see if id from our table column matches user id from session

    if not user:
        return jsonify({"message": "User not found"}), 401
    
    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "major": user.major,
        "graduation_year": user.graduation_year
    }), 200

@app.route("/api/me", methods=["PATCH"])
def update_info():

    user_id = session.get("user_id") #use () NOT [], []is for dictionary
    if not user_id:
        return jsonify({"message": "User not logged in"}), 401
    
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({"message": "User not found"}), 401
    
    #our session with cookies has now been verified and we are logged in
    #now we have to retrieve new information from incoming JSON request

    #validate incoming JSON
    data = request.get_json(silent = True)#silent = True returns None if JSON missing
    if not isinstance(data, dict)or not data:#not isinstance(data,dict) checks
    #whether data is NOT a dictionary 
    #not data checks WHETHER data is empty or contains no value 
        return jsonify({"message": "Invalid request data"}), 400

    #username
    if "username" in data:
        username = data.get("username")#temp variable

        if not isinstance(username, str) or not username.strip():
        #first if checks if submitted username isn't a string
        #second checks if username is empty after removing whitespace from both ends
            return jsonify({"message": "Invalid username"}), 400

        username = username.strip()#actually strips whitespace from both ends

        if len(username) > 80: #if length of username is greater than 80 char -> error
            return jsonify({"message": "Error username too long" }), 400
            
        existing_user = User.query.filter_by(username=username).first()
        #search database to see if username already exists

        if existing_user:
            #existing_user checks whether requested name already exists
            if existing_user.id != user.id:
                #existing_user.id != user.id checks whether username belongs to another
                #account rather than your own
                return jsonify({"message": "Username already exists"}), 409

        user.username = username

    if "email" in data:
        email = data.get("email")

        if not isinstance(email, str)or not email.strip():
            #check to see if email is a string and its not empty after whitespace
            return jsonify({"message": "Invalid email"}), 400
            #do this check first to make sure proper email (NO INTEGERS ETC) entered

        email = email.strip().lower()#normalize it to account for possible whitespace
        #or capitalization 

        #now with these next ones, once type and normalization is done, length and
        #format checks are interchangeable
        if len(email) > 120:
            return jsonify({"message": "Email is too long"}), 400

        if "@" not in email:
            return jsonify({"message": "Please enter a valid email"}), 400
        
        #do all these checks first before checking entered email to see if it exists
        #thats
        
        existing_user = User.query.filter_by(email=email).first()#existing object 
        #contains ENTIRE user object, not just their email

        if existing_user:
            if existing_user.id != user.id:
                return jsonify({"message": "Email already exists"}), 409

        user.email = email

    if "major" in data:
        major = data.get("major")

        if not isinstance(major, str) or not major.strip():
            return jsonify({"message": "Invalid major"}), 400
            
        major = major.strip()#dont .lower() here too as major will be displayed to others
        #email doesn't matter as it will be hidden from others
        
        if len(major) > 52:
            return jsonify({"message": "Error text too long"}), 400
        
        user.major = major


    if "graduation_year" in data:

        graduation_year = data.get("graduation_year")


        if not isinstance(graduation_year, int):#int's don't have strip() method
            return jsonify({"message": "Invalid graduation year"}), 400
        
        if graduation_year < 2020 or graduation_year > 2040:
            return jsonify({"message": "Invalid graduation year"}), 400

        user.graduation_year = graduation_year




    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"message": "Database constraint violation"}), 409

    return jsonify({"message": "Successfully updated user"}), 200

    



if __name__ == "__main__":
    with app.app_context():#gives SQLAlchemy access to our Flask apps config
        db.create_all()#creates any missing database tables defined by our models

    app.run(debug=True)
    #start the development server when we execute app.py in debug mode 