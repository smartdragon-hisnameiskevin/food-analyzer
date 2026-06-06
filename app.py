import os
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
from PIL import Image
import io
# 💡 dotenv 라이브러리 불러오기
from dotenv import load_dotenv
app = Flask(__name__)

# 💡 .env 파일의 환경 변수를 메모리에 로드합니다.
load_dotenv()

# 💡 os.environ을 통해 안전하게 키를 가져옵니다.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Gemini 클라이언트 초기화 (최신 google-genai SDK 기준)
client = genai.Client(api_key=GEMINI_API_KEY)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_food():
    if 'image' not in request.files:
        return jsonify({'error': '이미지 파일이 없습니다.'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': '선택된 파일이 없습니다.'}), 400

    try:
        # 1. 업로드된 이미지를 PIL 이미지 객체로 변환
        image_bytes = file.read()
        image = Image.open(io.BytesIO(image_bytes))

        # 2. Gemini에게 보낼 프롬프트 작성 (원하는 출력 형식을 지정)
        prompt = """
        제공된 식품 이미지의 성분을 분석해주세요.
        다음 형식을 지켜서 한국어로 답변해주세요:
        1. 예상 식품명:
        2. 주요 성분 및 영양소 (탄수화물, 단백질, 지방 등 대략적인 분석):
        3. 알레르기 주의 성분 (있다면):
        """

        # 3. Gemini 1.5 Flash 모델을 사용하여 이미지 분석 요청
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[image, prompt]
        )

        # 4. 분석 결과 반환
        return jsonify({'result': response.text})

    except Exception as e:
        return jsonify({'error': f'분석 중 오류가 발생했습니다: {str(e)}'}), 500

if __name__ == '__main__':
    # 개발용 서버 실행
    app.run(debug=True, port=5001)