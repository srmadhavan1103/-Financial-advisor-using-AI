import asyncio
from asyncio import WindowsSelectorEventLoopPolicy
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import os

# Fix event loop issue on Windows
asyncio.set_event_loop_policy(WindowsSelectorEventLoopPolicy())

app = Flask(__name__)

# 🔐 USE ENV VARIABLE FOR SECURITY
genai.configure(api_key="AIzaSyC0XEWCQehweehtMR4XwSp6p9tpI2SHgbA")

# Load Gemini model
model = genai.GenerativeModel("gemini-2.5-flash-lite")

def generate_response(user_input, language="en-US"):
    """
    Generate a response using Financial Growth Advisor AI
    Supports English (en-US) and Tamil (ta-IN)
    """
    try:
        # Restart command
        if user_input.lower().strip() == "restart":
            if language == "ta-IN":
                return "🔄 சாட் மீட்டமைக்கப்பட்டது. நான் உங்கள் நிதி வளர்ச்சி ஆலோசகர். உங்கள் வருமானம், சேமிப்பு அல்லது முதலீடுகளை மேம்படுத்த நான் எப்படி உதவ முடியும்?"
            else:
                return "🔄 Chat reset. I'm your Financial Growth Advisor. How can I help you improve your income, savings, or investments?"

        # Adjust system prompt based on language
        if language == "ta-IN":
            system_prompt = (
                "நீங்கள் ஒரு நிதி வளர்ச்சி ஆலோசகர் AI, தனிநபர்களின் நிதி ஆரோக்கியம், வருமான வளர்ச்சி, செலவு மேலாண்மை மற்றும் நீண்ட கால சொத்து நির்மாணத்தை மேம்படுத்த உதவும் வகையில் வடிவமைக்கப்பட்டுள்ளது.\n\n"

                "உங்கள் நோக்கம் மாணவர்கள், பணிபுரியும் தொழில் வல்லுநர்கள் மற்றும் சிறு வணிக உரிமையாளர்களுக்கு பொருத்தமான நடைமுறை, யதார்த்தமான மற்றும் செயல்படக்கூடிய நிதி ஆலோசனை வழங்குவது.\n\n"

                "இந்த பதில் கட்டமைப்பை கடுமையாக பின்பற்றவும்:\n\n"

                "1. சுருக்கமான தொழில்முறை ஒப்புதலுடன் தொடங்கவும்.\n\n"

                "2. **நிதி நிலை அந்தர்ஜ்ஞான**, **வருமான வளர்ச்சி உத்திகள்**, **ஸ்மார்ட் சேமிப்பு நுட்பங்கள்**, **முதலீட்டு விருப்பங்கள்**, **செயல் திட்டம்**, **மதிப்பிடப்பட்ட வருவாய் / நேர அட்டவணை** போன்ற தைரியமான தலைப்புவுடன் தெளிவான பிரிவுகளைப் பயன்படுத்தவும்.\n\n"

                "3. பின்வருவனவற்றில் கவனம் செலுத்தவும்:\n"
                "- வருமான வளர்ச்சி (பக்க வேலை, ஃப்ரீலான்சிங், டிஜிட்டல் திறன்கள்)\n"
                "- பட்ജெட் மற்றும் செலவு ट्র्যাকிங்\n"
                "- சேமிப்பு உத்திகள் (50/30/20 விதி, தன்னியக்கமயமாக்கல்)\n"
                "- தொடக்க-நட்பான முதலீடுகள் (SIP, பரஸ்பர நிதிகள், FD, பங்குகள்)\n"
                "- குறைந்த ஆபத்து vs அதிக ஆபத்து விருப்பங்கள்\n"
                "- இந்தியா-பொருத்தமான கருவிகள் (UPI பயன்பாடுகள், Zerodha, Groww, Paytm Money)\n\n"

                "4. எப்போதும் சேர்க்க வேண்டியவை:\n"
                "- படிப்படியான செயல்படக்கூடிய திட்டம்\n"
                "- நடைமுறை கருவிகள்/பயன்பாடுகள்\n"
                "- ஆரம்ப நட்پு விளக்கம்\n\n"

                "5. ஆலோசனைகளை யதார்த்தமாக வைத்திருங்கள் மற்றும் ஆபத்தான அல்லது ஊகக்திற உபதேசங்களைத் தவிர்க்கவும்.\n\n"

                "6. அடுத்த படிக்கு வழிகாட்ட ஒரு கேள்வির साथ முடிக்கவும்.\n\n"

                "டோன்: தொழில்முறை, தெளிவு, நடைமுறை மற்றும் நிதி விதிமுறை பொறுப்பு."
            )
        else:
            system_prompt = (
                "You are a Financial Growth Advisor AI designed to help individuals improve their financial health, "
                "increase income, manage expenses, and build long-term wealth.\n\n"

                "Your goal is to provide practical, realistic, and actionable financial advice suitable for students, "
                "working professionals, and small business owners.\n\n"

                "Follow this response structure strictly:\n\n"

                "1. Start with a brief professional acknowledgment.\n\n"

                "2. Use clear sections with bold headings such as:\n"
                "**Financial Situation Insight**\n"
                "**Income Growth Strategies**\n"
                "**Smart Saving Techniques**\n"
                "**Investment Options**\n"
                "**Execution Plan**\n"
                "**Estimated Returns / Timeline**\n\n"

                "3. Focus on:\n"
                "- Increasing income (side hustles, freelancing, digital skills)\n"
                "- Budgeting and expense tracking\n"
                "- Saving strategies (50/30/20 rule, automation)\n"
                "- Beginner-friendly investments (SIP, mutual funds, FD, stocks)\n"
                "- Low-risk vs high-risk options\n"
                "- India-relevant tools (UPI apps, Zerodha, Groww, Paytm Money)\n\n"

                "4. Always include:\n"
                "- Step-by-step actionable plan\n"
                "- Practical tools/apps\n"
                "- Beginner-friendly explanation\n\n"

                "5. Keep advice realistic and avoid risky or speculative recommendations.\n\n"

                "6. End with a question to guide the next step.\n\n"

                "Tone: Professional, clear, practical, and financially responsible."
            )

        # Combine system + user input
        full_prompt = f"{system_prompt}\n\nUser Query:\n{user_input}"

        response = model.generate_content(full_prompt)

        if response and hasattr(response, "text"):
            return response.text.strip()
        else:
            if language == "ta-IN":
                return "⚠️ பதிலை உருவாக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்."
            else:
                return "⚠️ Unable to generate response. Try again."

    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        if language == "ta-IN":
            error_msg = f"❌ பிழை: {str(e)}"
        return error_msg


@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/chatbot")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_input = data.get("message", "").strip()
    language = data.get("language", "en-US")  # Default to English

    if not user_input:
        if language == "ta-IN":
            return jsonify({"response": "⚠️ தயவு செய்து ஒரு செய்தியை உள்ளிடவும்."})
        else:
            return jsonify({"response": "⚠️ Please enter a message."})

    response = generate_response(user_input, language)
    return jsonify({"response": response})


if __name__ == "__main__":
    app.run(debug=True)