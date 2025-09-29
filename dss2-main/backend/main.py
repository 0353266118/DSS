# main.py
from fastapi import FastAPI, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import json, os
from typing import Dict, Any

# Import hàm topsis đã được nâng cấp
from .topsis import topsis_score

app = FastAPI()

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Cấu hình đường dẫn ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
frontend_path = os.path.join(BASE_DIR, "..", "frontend")
data_path = os.path.join(BASE_DIR, "data") 

# --- Phục vụ file tĩnh và trang chủ ---
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))

# --- API Cung cấp dữ liệu ---
@app.get("/api/jobs")
async def get_jobs():
    with open(os.path.join(data_path, "jobs.json"), "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/questions")
async def get_questions():
    with open(os.path.join(data_path, "questions.json"), "r", encoding="utf-8") as f:
        return json.load(f)

# --- API TÍNH TOÁN HYBRID (ĐÃ SỬA LỖI VÀ HOÀN CHỈNH) ---
@app.post("/api/compute")
async def compute(data: Dict[str, Any] = Body(...)):
    job_position = data.get("job")
    user_weights_input = data.get("weights")
    user_scores = data.get("user_scores")
    full_name = data.get("fullName", "Bạn")

    if not all([job_position, user_weights_input, user_scores]):
        raise HTTPException(status_code=400, detail="Thiếu thông tin cần thiết từ người dùng")

    # 1. Tải dữ liệu thị trường
    with open(os.path.join(data_path, "jobs.json"), "r", encoding="utf-8") as f:
        all_jobs_data = json.load(f)
    
    job_data = next((j for j in all_jobs_data if j["position"] == job_position), None)
    if not job_data:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy dữ liệu cho vị trí '{job_position}'")

    # Sửa lỗi: Đọc đúng key từ jobs.json (key là 'skills')
    skills_data_dict = job_data.get("skills", {})
    if not skills_data_dict:
        raise HTTPException(status_code=404, detail="Dữ liệu tiêu chí kỹ năng không tồn tại trong jobs.json")

    # 2. Xây dựng Ma trận quyết định với 6 TIÊU CHÍ
    alternatives = []
    decision_matrix = []

    # Lặp qua dictionary skills
    for skill_name, criteria in skills_data_dict.items():
        alternatives.append(skill_name)
        
        # SỬA LỖI Ở ĐÂY: criteria bây giờ là một dictionary, có thể dùng .get()
        c1 = criteria.get('Job_Relevance', 5)
        c2 = criteria.get('Market_Demand', 5)
        c3 = criteria.get('Learning_Effort', 5)
        c4 = criteria.get('Adaptability', 5)
        c5 = criteria.get('Future_Growth', 5)
        
        # Tiêu chí 6 (Động) - MỨC ĐỘ CẦN CẢI THIỆN
        user_score = user_scores.get(skill_name.lower(), 3)
        market_requirement = c1
        gap = market_requirement - (user_score * 2)
        c6 = max(0, gap)
        
        decision_matrix.append([c1, c2, c3, c4, c5, c6])

    # 3. Chuẩn bị Trọng số và Tác động cho TOPSIS
    user_weights_list = [
        user_weights_input.get('relevance', 0.2),
        user_weights_input.get('demand', 0.2),
        user_weights_input.get('effort', 0.2),
        user_weights_input.get('adaptability', 0.2),
        user_weights_input.get('growth', 0.2),
        0.3 # Trọng số mặc định cho tiêu chí "Cần cải thiện"
    ]
    total_weight = sum(user_weights_list)
    weights = [w / total_weight for w in user_weights_list]

    impacts = [1, 1, -1, 1, 1, 1]

    # 4. Gọi hàm TOPSIS
    if not decision_matrix:
        raise HTTPException(status_code=500, detail="Không có dữ liệu kỹ năng để xử lý.")
        
    scores = topsis_score(decision_matrix, weights, impacts)

    # 5. Xử lý và trả về kết quả phong phú
    results = []
    for i, skill_name in enumerate(alternatives):
        results.append({"skill": skill_name.replace('_', ' ').title(), "score": round(scores[i], 4)})
    results.sort(key=lambda x: x["score"], reverse=True)

    summary_text = f"Chào {full_name}, dựa trên năng lực và ưu tiên của bạn, hệ thống đã phân tích và đưa ra các gợi ý sau cho vị trí {job_position}:"

    return {
        "summary_text": summary_text,
        "recommend_top": results[:5],
        "recommend_company": job_data.get("recommended_companies", []),
        "recommend_learning_path": job_data.get("learning_paths", [])
    }