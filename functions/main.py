import os
import google.generativeai as genai
from flask import Flask, request, jsonify
from flask_cors import CORS
from firebase_admin import initialize_app
from firebase_functions import https_fn
from dotenv import load_dotenv

# .env 파일에서 환경 변수를 로드합니다.
# 로컬에서 테스트할 때 functions 폴더에 .env 파일을 만들고 GOOGLE_API_KEY="여러분의API키"를 추가하세요.
# Firebase에 배포할 때는 환경 변수를 직접 설정해야 합니다.
load_dotenv()

# Firebase 앱 초기화
initialize_app()

# Flask 앱 생성
app = Flask(__name__)
CORS(app)  # 모든 경로에 대해 CORS 활성화

# Gemini API 설정
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다.")
genai.configure(api_key=api_key)

# 사용할 Gemini 모델 설정
model = genai.GenerativeModel('gemini-2.5-pro')

@app.route('/convert', methods=['POST'])
def convert_message():
    """
    사용자 입력을 받아 업무용 말투로 변환하는 API 엔드포인트
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "잘못된 요청입니다. JSON 본문이 필요합니다."}), 400

        original_text = data.get('text')
        recipient = data.get('recipient')

        if not original_text or not recipient:
            return jsonify({"error": "'text'와 'recipient' 필드는 필수입니다."}), 400

        # AI에게 전달할 프롬프트 구성
        prompt = f"""
        당신은 한국 직장 문화에 매우 익숙한 커뮤니케이션 전문가입니다.
        다음은 직장 동료에게 전달할 메시지의 핵심 내용과 메시지를 받는 대상입니다.
        이 내용을 바탕으로, 메시지를 받는 대상에게 가장 적절하고 정중한 업무용 말투의 문장 3가지를 생성해주세요.
        문장 3개를 생성한 가운데 가장 적합한 메세지 1개만 출력해주세요!
        각 문장은 줄바꿈으로 구분해주세요.

        - 핵심 내용: "{original_text}"
        - 메시지 수신 대상: {recipient}
        """

        # Gemini API 호출
        response = model.generate_content(prompt)
        
        # 생성된 텍스트 반환
        converted_text = response.text.strip()
        
        return jsonify({"converted_text": converted_text})

    except Exception as e:
        print(f"Error during conversion: {e}")
        return jsonify({"error": "메시지 변환 중 오류가 발생했습니다.", "details": str(e)}), 500

# Flask 앱을 Firebase HTTP 함수로 노출
@https_fn.on_request()
def business_converter(req: https_fn.Request) -> https_fn.Response:
    """Flask 앱을 Firebase Functions로 감싸는 함수"""
    with app.request_context(req.environ):
        return app.full_dispatch_request()
