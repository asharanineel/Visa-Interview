
# from flask import Flask, request, jsonify
# from flask_cors import CORS  # Import CORS
# from agent import VisaAgent
# from database import save_to_db
# import logging
# import os

# app = Flask(__name__)

# # Enable CORS for the app
# CORS(app)  # This will allow CORS for all domains by default

# # Set up logging for the app module
# if not os.path.exists('logs'):
#     os.makedirs('logs')

# logger = logging.getLogger("app")
# logger.setLevel(logging.INFO)
# if not logger.handlers:
#     file_handler = logging.FileHandler('logs/app.log')
#     formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
#     file_handler.setFormatter(formatter)
#     logger.addHandler(file_handler)

# sessions = {}

# @app.route("/start-test", methods=["POST"])
# def start_test():
#     user_data = request.json
#     user_id = user_data.get("user_id")
    
#     if not user_id:
#         logger.warning("User ID is missing in start-test request.")
#         return jsonify({"error": "User ID is required"}), 400
    
#     sessions[user_id] = VisaAgent(user_data)
#     first_question = sessions[user_id].generate_question()
#     logger.info(f"Test started for user {user_id}")
#     return jsonify({"message": "Test started", "first_question": first_question})

# @app.route("/submit-response", methods=["POST"])
# def submit_response():
#     data = request.json
#     user_id = data.get("user_id")
#     answer = data.get("answer")
    
#     if not user_id or not answer:
#         logger.warning("Missing required fields in submit-response request.")
#         return jsonify({"error": "Missing required fields"}), 400
    
#     agent = sessions.get(user_id)
#     if not agent:
#         logger.warning(f"Session not found for user {user_id}")
#         return jsonify({"error": "Session not found. Start test first."}), 404
    
#     agent.store_response(answer)
    
#     if len(agent.responses) >= 10:
#         save_to_db({"user_data": agent.user_data, "responses": agent.responses, "feedback": agent.feedback})
#         logger.info(f"Test completed for user {user_id}. Data saved to DB.")
#         del sessions[user_id]
#         return jsonify({"message": "Test completed", "feedback": agent.feedback})
    
#     next_question = agent.generate_question()
#     if not next_question:
#         logger.info(f"Test completed for user {user_id} with no further questions.")
#         return jsonify({"message": "Test completed", "feedback": agent.feedback})
    
#     logger.info(f"Next question generated for user {user_id}")
#     return jsonify({"next_question": next_question})

# if __name__ == "__main__":
#     app.run(debug=True, port=5013, host="0.0.0.0")



# from flask import Flask, request, jsonify
# from flask_cors import CORS  # Import CORS
# from agent import VisaAgent
# from database import save_to_db
# import logging
# import os

# app = Flask(__name__)

# # Enable CORS for the app
# CORS(app)  # This will allow CORS for all domains by default

# # Set up logging for the app module
# if not os.path.exists('logs'):
#     os.makedirs('logs')

# logger = logging.getLogger("app")
# logger.setLevel(logging.INFO)
# if not logger.handlers:
#     file_handler = logging.FileHandler('logs/app.log')
#     formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
#     file_handler.setFormatter(formatter)
#     logger.addHandler(file_handler)

# sessions = {}

# @app.route("/start-test", methods=["POST"])
# def start_test():
#     user_data = request.json
#     user_id = user_data.get("user_id")
    
#     if not user_id:
#         logger.warning("User ID is missing in start-test request.")
#         return jsonify({"error": "User ID is required"}), 400
    
#     sessions[user_id] = VisaAgent(user_data)
#     first_question = sessions[user_id].generate_question()
#     logger.info(f"Test started for user {user_id}")
#     return jsonify({"message": "Test started", "first_question": first_question})

# @app.route("/submit-response", methods=["POST"])
# def submit_response():
#     data = request.json
#     user_id = data.get("user_id")
#     answer = data.get("answer")
    
#     if not user_id or not answer:
#         logger.warning("Missing required fields in submit-response request.")
#         return jsonify({"error": "Missing required fields"}), 400
    
#     agent = sessions.get(user_id)
#     if not agent:
#         logger.warning(f"Session not found for user {user_id}")
#         return jsonify({"error": "Session not found. Start test first."}), 404
    
#     agent.store_response(answer)
    
#     if len(agent.responses) >= 10:
#         save_to_db({"user_data": agent.user_data, "responses": agent.responses, "feedback": agent.feedback})
#         logger.info(f"Test completed for user {user_id}. Data saved to DB.")
#         del sessions[user_id]
#         return jsonify({"message": "Test completed", "feedback": agent.feedback})
    
#     next_question = agent.generate_question()
#     if not next_question:
#         logger.info(f"Test completed for user {user_id} with no further questions.")
#         return jsonify({"message": "Test completed", "feedback": agent.feedback})
    
#     logger.info(f"Next question generated for user {user_id}")
#     return jsonify({"next_question": next_question})

# if __name__ == "__main__":
#     app.run(debug=True, port=5013, host="0.0.0.0")

# modified on 3/12/2025

from flask import Flask, request, jsonify
from flask_cors import CORS
from agent import VisaAgent, whisper_client
from database import save_to_db
import logging
import os
import tempfile # Needed for saving audio chunks temporarily

app = Flask(__name__)
CORS(app)

# --- Logging ---
if not os.path.exists('logs'):
    os.makedirs('logs')

logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler('logs/app.log')
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

sessions = {}

@app.route("/start-test", methods=["POST"])
def start_test():
    user_data = request.json
    user_id = user_data.get("user_id")
    
    if not user_id:
        return jsonify({"error": "User ID is required"}), 400
    
    # Initialize agent (Now checks for visa_type inside user_data)
    sessions[user_id] = VisaAgent(user_data)
    
    # Generate Question 1 based on specific context
    first_question = sessions[user_id].generate_question()
    
    logger.info(f"Test started for user {user_id} | Type: {user_data.get('visa_type')}")
    return jsonify({"message": "Test started", "first_question": first_question})

def transcribe_audio(audio_file):
    """
    Helper to transcribe audio using the globally initialized Whisper client.
    """
    if not whisper_client:
        logger.error("Whisper client is not active.")
        return None
    
    try:
        # Create a temp file to store the upload so openai library can read it
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
            audio_file.save(temp_audio.name)
            temp_path = temp_audio.name
            
        with open(temp_path, "rb") as audio:
            transcript = whisper_client.audio.transcriptions.create(
                model="whisper-1", 
                file=audio
            )
        
        # Clean up the temp file
        os.remove(temp_path)
        return transcript.text
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        return None

@app.route("/submit-response", methods=["POST"])
def submit_response():
    user_id = None
    answer_text = None

    # --- SCENARIO 1: Audio Upload (Multipart/Form-Data) ---
    if 'audio' in request.files:
        user_id = request.form.get("user_id")
        audio_file = request.files['audio']
        
        if not user_id:
            return jsonify({"error": "User ID missing in form data"}), 400
            
        # Perform STT (Speech to Text)
        transcribed_text = transcribe_audio(audio_file)
        
        if not transcribed_text:
            return jsonify({"error": "Audio could not be transcribed"}), 500
            
        answer_text = transcribed_text
        logger.info(f"Transcribed audio for {user_id}: {answer_text}")

    # --- SCENARIO 2: Text Input (JSON) ---
    elif request.is_json:
        data = request.json
        user_id = data.get("user_id")
        answer_text = data.get("answer")
    
    # --- Validation ---
    if not user_id or not answer_text:
        return jsonify({"error": "Missing required fields"}), 400
    
    agent = sessions.get(user_id)
    if not agent:
        return jsonify({"error": "Session not found. Start test first."}), 404
    
    # --- Process Response ---
    agent.store_response(answer_text)
    
    # Check if interview is done (10 questions)
    if len(agent.responses) >= 10:
        # Generate Feedback
        feedback = agent.generate_feedback()
        
        # Save to DB
        save_to_db({
            "user_data": agent.user_data, 
            "responses": agent.responses, 
            "feedback": feedback
        })
        
        logger.info(f"Test completed for user {user_id}")
        del sessions[user_id]
        return jsonify({
            "message": "Test completed", 
            "feedback": feedback,
            "user_said": answer_text # Return text so frontend can show what was heard
        })
    
    # Generate Next Question
    next_question = agent.generate_question()
    
    return jsonify({
        "next_question": next_question,
        "user_said": answer_text # Useful for UI verification
    })

if __name__ == "__main__":
    app.run(debug=True, port=5013, host="0.0.0.0")